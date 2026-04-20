/**
 * Converts a raw base64 string (as stored in the DB) to a proper data URI.
 * Detects PNG / JPEG / GIF / WEBP from the base64 header bytes.
 * Also handles the case where the full data URI was stored directly.
 */
export function toImgSrc(base64) {
  if (!base64) return ''
  if (base64.startsWith('data:')) return base64
  if (base64.startsWith('iVBOR')) return `data:image/png;base64,${base64}`
  if (base64.startsWith('/9j/'))  return `data:image/jpeg;base64,${base64}`
  if (base64.startsWith('R0lGOD')) return `data:image/gif;base64,${base64}`
  if (base64.startsWith('UklGR')) return `data:image/webp;base64,${base64}`
  return `data:image/jpeg;base64,${base64}` // safe fallback
}
