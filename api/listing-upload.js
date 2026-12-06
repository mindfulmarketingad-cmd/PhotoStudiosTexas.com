// Issues short-lived Vercel Blob client-upload tokens for a claimed listing's photos.
// The edit token travels in clientPayload; uploads are limited to that listing's own folder.
const core = require("../lib/claims/core");

const ALLOWED = ["image/jpeg", "image/png", "image/webp"];

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return core.send(res, 405, { error: "Method not allowed" });
  }
  if (!core.allowedOrigin(req)) return core.send(res, 403, { error: "Forbidden" });
  try {
    const { handleUpload } = await import("@vercel/blob/client");
    const body = await core.readBody(req);
    const json = await handleUpload({
      body,
      request: req,
      onBeforeGenerateToken: async (pathname, clientPayload) => {
        const rec = await core.recordForToken(clientPayload);
        if (!rec) throw new Error("This edit link is not valid.");
        const prefix = core.uploadPrefix(rec.studioKey);
        if (!pathname.startsWith(prefix) || !/^[A-Za-z0-9._\- ()]{1,120}$/.test(pathname.slice(prefix.length))) {
          throw new Error("Invalid file name");
        }
        return { allowedContentTypes: ALLOWED, maximumSizeInBytes: 10 * 1024 * 1024, addRandomSuffix: true };
      },
      onUploadCompleted: async () => {},
    });
    return core.send(res, 200, json);
  } catch (e) {
    return core.send(res, 400, { error: String((e && e.message) || e) });
  }
};
