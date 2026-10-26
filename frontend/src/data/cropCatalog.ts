/**
 * Crop thumbnail paths under `frontend/public/crops/`.
 * Add one image per file name (JPG); missing files show a letter placeholder.
 */
const CROP_IMAGE_BY_CODE: Record<string, string> = {
  TOMATO: "/crops/tomato.jpg",
  ONION: "/crops/onion.jpg",
  POTATO: "/crops/potato.jpg",
  BRINJAL: "/crops/brinjal.jpg",
  CABBAGE: "/crops/cabbage.jpg",
  CAULIFLOWER: "/crops/cauliflower.jpg",
  CARROT: "/crops/carrot.jpg",
  BANANA: "/crops/banana.jpg",
  MANGO: "/crops/mango.jpg",
  RICE: "/crops/rice.jpg",
  WHEAT: "/crops/wheat.jpg",
  ORANGE: "/crops/orange.jpg",
  PINEAPPLE: "/crops/pineapple.jpg",
  PAPAYA: "/crops/papaya.jpg",
  CUCUMBER: "/crops/cucumber.jpg",
  BITTER_GOURD: "/crops/bitter-gourd.jpg",
}

/** Resolve API / display name to catalog code (e.g. "Tomato (Local)" → TOMATO). */
export function cropNameToCode(name: string): string {
  const base = name.split("(")[0].trim()
  return base.toUpperCase().replace(/\s+/g, "_")
}

export function getCropImagePath(code: string): string {
  const normalized = code.trim().toUpperCase()
  return CROP_IMAGE_BY_CODE[normalized] ?? `/crops/${normalized.toLowerCase().replace(/_/g, "-")}.jpg`
}

export const CROP_IMAGE_FILENAMES = Object.values(CROP_IMAGE_BY_CODE).map((path) =>
  path.replace("/crops/", ""),
)
