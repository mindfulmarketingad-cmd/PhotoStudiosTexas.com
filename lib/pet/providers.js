const { fullPrompt } = require("./catalog");

const promptFor = ({ style, prompt }) => prompt || fullPrompt(style);

const PROVIDERS = ["hf-space", "huggingface", "pollinations", "cloudflare", "gateway"];

function resolveProvider() {
  const explicit = String(process.env.IMAGE_PROVIDER || "").trim().toLowerCase();
  if (explicit) {
    if (!PROVIDERS.includes(explicit)) {
      const error = new Error(`IMAGE_PROVIDER must be one of: ${PROVIDERS.join(", ")}.`);
      error.status = 503;
      error.code = "config";
      throw error;
    }
    return explicit;
  }
  if (process.env.POLLINATIONS_API_KEY) return "pollinations";
  if (process.env.HF_TOKEN) return "huggingface";
  if (process.env.CLOUDFLARE_API_TOKEN && process.env.CLOUDFLARE_ACCOUNT_ID) return "cloudflare";
  return "hf-space";
}

function missing(message) {
  const error = new Error(message);
  error.status = 503;
  error.code = "config";
  return error;
}

async function bufferFromResponse(res) {
  const type = String(res.headers.get("content-type") || "");
  if (type.startsWith("image/")) {
    return { buffer: Buffer.from(await res.arrayBuffer()), mime: type.split(";")[0] };
  }
  const text = await res.text();
  let json;
  try { json = JSON.parse(text); } catch (e) { json = null; }
  if (!res.ok) {
    const message = (json && (json.error?.message || json.error || json.message)) || text.slice(0, 300) || `Image model returned ${res.status}`;
    const error = new Error(typeof message === "string" ? message : "The image model returned an error.");
    error.status = res.status === 429 ? 429 : 502;
    throw error;
  }
  return { json, mime: type };
}

function imageFromJson(json) {
  if (!json) return null;
  const item = json.data && json.data[0];
  if (item && item.b64_json) return Buffer.from(item.b64_json, "base64");
  const content = json.choices?.[0]?.message?.content;
  const parts = Array.isArray(content) ? content : [];
  for (const part of parts) {
    const url = part.image_url?.url || part.url || "";
    const match = /^data:image\/[a-z0-9.+-]+;base64,([a-z0-9+/=\s]+)$/i.exec(url);
    if (match) return Buffer.from(match[1], "base64");
    if (part.b64_json) return Buffer.from(part.b64_json, "base64");
  }
  if (typeof content === "string") {
    const match = /data:image\/[a-z0-9.+-]+;base64,([a-z0-9+/=\s]+)/i.exec(content);
    if (match) return Buffer.from(match[1], "base64");
  }
  if (typeof json.result === "string") return Buffer.from(json.result, "base64");
  if (json.result && typeof json.result.image === "string") return Buffer.from(json.result.image, "base64");
  return null;
}

async function hfSpaceOnce({ imageBuffer, style, prompt }) {
  const space = (process.env.HF_SPACE_URL || "https://timbrooks-instruct-pix2pix.hf.space").replace(/\/$/, "");
  const headers = {};
  if (process.env.HF_TOKEN) headers.Authorization = `Bearer ${process.env.HF_TOKEN}`;
  const form = new FormData();
  form.append("files", new Blob([imageBuffer], { type: "image/jpeg" }), "pet.jpg");
  const uploaded = await fetch(`${space}/gradio_api/upload`, {
    method: "POST",
    headers,
    body: form,
    signal: AbortSignal.timeout(20000),
  });
  if (!uploaded.ok) throw new Error(`The free image model could not take the photo (${uploaded.status}).`);
  const paths = await uploaded.json();
  const filePath = Array.isArray(paths) ? paths[0] : "";
  if (!filePath) throw new Error("The free image model did not accept the photo.");
  const started = await fetch(`${space}/gradio_api/call/generate`, {
    method: "POST",
    headers: { ...headers, "Content-Type": "application/json" },
    body: JSON.stringify({
      data: [
        { path: filePath, meta: { _type: "gradio.FileData" } },
        promptFor({ style, prompt }),
        Number(style.steps) || 20,
        "Fix Seed",
        Math.floor(Math.random() * 1e9),
        "Fix CFG",
        Number(style.textCfg) || 7.5,
        Number(style.imageCfg) || 1.2,
      ],
    }),
    signal: AbortSignal.timeout(20000),
  });
  if (!started.ok) throw new Error(`The free image model did not start (${started.status}).`);
  const startJson = await started.json();
  const eventId = startJson.event_id;
  if (!eventId) throw new Error("The free image model did not start.");
  const stream = await fetch(`${space}/gradio_api/call/generate/${eventId}`, { headers, signal: AbortSignal.timeout(52000) });
  const text = await stream.text();
  if (/^event:\s*error/im.test(text)) {
    const detail = (text.match(/data:\s*(.*)/) || [])[1] || "";
    if (/quota|ZeroGPU/i.test(detail)) {
      throw new Error("The free image model is busy. Wait a few seconds and try again.");
    }
    throw new Error("The free image model failed. Try again in a moment.");
  }
  let last = "";
  for (const line of text.split("\n")) {
    if (line.startsWith("data:")) last = line.slice(5).trim();
  }
  if (!last) throw new Error("The free image model did not return a portrait. Try again.");
  const data = JSON.parse(last);
  const file = Array.isArray(data) ? data[data.length - 1] : null;
  const url = file && (file.url || (file.path ? `${space}/gradio_api/file=${file.path}` : ""));
  if (!url) throw new Error("The free image model returned an empty portrait.");
  const image = await fetch(url, { headers, signal: AbortSignal.timeout(20000) });
  if (!image.ok) throw new Error("The finished portrait could not be downloaded.");
  return { buffer: Buffer.from(await image.arrayBuffer()), mime: "image/webp", provider: "hf-space" };
}

async function hfSpace(input) {
  let last;
  for (let attempt = 1; attempt <= 2; attempt++) {
    try {
      return await hfSpaceOnce(input);
    } catch (error) {
      last = error;
      if (!/busy|try again|failed/i.test(error.message) || attempt === 2) break;
      await new Promise((resolve) => setTimeout(resolve, 4000));
    }
  }
  throw last;
}

async function huggingface({ imageBuffer, style, prompt }) {
  const token = process.env.HF_TOKEN;
  if (!token) throw missing("HF_TOKEN is not set. Create a free token at https://huggingface.co/settings/tokens (no credit card).");
  const model = process.env.HF_IMAGE_MODEL || "timbrooks/instruct-pix2pix";
  const res = await fetch(`https://router.huggingface.co/hf-inference/models/${model}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", Accept: "image/jpeg" },
    body: JSON.stringify({
      inputs: imageBuffer.toString("base64"),
      parameters: {
        prompt: promptFor({ style, prompt }),
        guidance_scale: Number(style.textCfg) || 7.5,
        image_guidance_scale: Number(style.imageCfg) || 1.2,
        num_inference_steps: Number(style.steps) || 20,
      },
    }),
    signal: AbortSignal.timeout(55000),
  });
  const parsed = await bufferFromResponse(res);
  if (parsed.buffer) return { ...parsed, provider: "huggingface" };
  const buffer = imageFromJson(parsed.json);
  if (!buffer) throw new Error("Hugging Face did not return an image.");
  return { buffer, mime: "image/jpeg", provider: "huggingface" };
}

async function pollinations({ imageBuffer, style, prompt }) {
  const key = process.env.POLLINATIONS_API_KEY;
  if (!key) {
    throw missing("POLLINATIONS_API_KEY is not set. Create a free secret key at https://enter.pollinations.ai (no credit card) and set IMAGE_PROVIDER=pollinations.");
  }
  const form = new FormData();
  form.append("image", new Blob([imageBuffer], { type: "image/jpeg" }), "pet.jpg");
  form.append("prompt", promptFor({ style, prompt }));
  form.append("model", process.env.POLLINATIONS_MODEL || "kontext");
  form.append("size", process.env.POLLINATIONS_SIZE || "1024x1024");
  form.append("response_format", "b64_json");
  const res = await fetch("https://gen.pollinations.ai/v1/images/edits", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}` },
    body: form,
    signal: AbortSignal.timeout(55000),
  });
  const parsed = await bufferFromResponse(res);
  if (parsed.buffer) return { ...parsed, provider: "pollinations" };
  const direct = parsed.json && parsed.json.data && parsed.json.data[0] && parsed.json.data[0].url;
  if (direct) {
    const image = await fetch(direct, { signal: AbortSignal.timeout(20000) });
    if (!image.ok) throw new Error("Pollinations returned an image URL that failed.");
    return { buffer: Buffer.from(await image.arrayBuffer()), mime: "image/jpeg", provider: "pollinations" };
  }
  const buffer = imageFromJson(parsed.json);
  if (!buffer) throw new Error("Pollinations did not return an image.");
  return { buffer, mime: "image/png", provider: "pollinations" };
}

async function cloudflare({ imageBuffer, style, prompt }) {
  const token = process.env.CLOUDFLARE_API_TOKEN;
  const account = process.env.CLOUDFLARE_ACCOUNT_ID;
  if (!token || !account) {
    throw missing("Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN from a free Cloudflare account (Workers AI, no credit card) and IMAGE_PROVIDER=cloudflare.");
  }
  const model = process.env.CLOUDFLARE_IMAGE_MODEL || "@cf/runwayml/stable-diffusion-v1-5-img2img";
  const res = await fetch(`https://api.cloudflare.com/client/v4/accounts/${account}/ai/run/${model}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      prompt: promptFor({ style, prompt }),
      image_b64: imageBuffer.toString("base64"),
      strength: 0.72,
      num_steps: Math.min(20, Number(style.steps) || 20),
      guidance: Number(style.textCfg) || 7.5,
      negative_prompt: "text, watermark, letters, frame, human, extra limbs",
    }),
    signal: AbortSignal.timeout(55000),
  });
  const parsed = await bufferFromResponse(res);
  if (parsed.buffer) return { ...parsed, provider: "cloudflare" };
  const buffer = imageFromJson(parsed.json);
  if (!buffer) throw new Error("Cloudflare Workers AI did not return an image.");
  return { buffer, mime: "image/jpeg", provider: "cloudflare" };
}

async function gateway({ imageBuffer, style, prompt }) {
  const key = process.env.AI_GATEWAY_API_KEY || process.env.VERCEL_OIDC_TOKEN;
  if (!key) throw missing("Set AI_GATEWAY_API_KEY, or deploy on Vercel with OIDC, and set IMAGE_PROVIDER=gateway.");
  const model = process.env.PET_IMAGE_MODEL || "google/gemini-2.5-flash-image";
  const res = await fetch("https://ai-gateway.vercel.sh/v1/chat/completions", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      model,
      messages: [{
        role: "user",
        content: [
          { type: "text", text: promptFor({ style, prompt }) },
          { type: "image_url", image_url: { url: `data:image/jpeg;base64,${imageBuffer.toString("base64")}` } },
        ],
      }],
    }),
    signal: AbortSignal.timeout(55000),
  });
  const parsed = await bufferFromResponse(res);
  if (parsed.buffer) return { ...parsed, provider: "gateway" };
  const buffer = imageFromJson(parsed.json);
  if (!buffer) throw new Error("The AI Gateway did not return an image.");
  return { buffer, mime: "image/png", provider: "gateway" };
}

const RUNNERS = { "hf-space": hfSpace, huggingface, pollinations, cloudflare, gateway };

async function editImage(input) {
  const name = input.provider || resolveProvider();
  const runner = RUNNERS[name];
  if (!runner) throw missing(`Unknown image provider ${name}.`);
  return runner(input);
}

module.exports = { editImage, resolveProvider, PROVIDERS };
