"""Writes PROMPTS.md: what to type into Nano Banana (Gemini), in which order, and what to save each image as."""
import json

from .templates import T

LIGHT = dict(day="clear natural daylight", golden="low warm sun, long shadows", noir="overcast night, cold light, wet ground", harmattan="dusty harmattan haze, pale sun, soft shadows", clean="soft bright daylight, clean whites")
STYLE = dict(holdout="editorial drone and street photography, honest and slightly gritty", doorway="interior photography on a 24 mm lens, straight vertical lines", thennow="cinematic architectural photography, deep shadows", gate="bold documentary photography, rich colour", receipt="bright documentary photography, natural colour")
RULES = "Vertical 9:16. Photorealistic. No text, no numbers, no logos, no watermark, no people's faces. Keep the bottom quarter plain (floor, road, grass or water) and leave open space near the top: titles and captions go there. Show clear depth: something close to the camera, the subject in the middle, something far behind."


def order(im):
    """Base images first, then the ones made from them."""
    out = []
    def visit(n):
        if n in out: return
        im[n].get("pair_of") and visit(str(im[n]["pair_of"])); out.append(n)
    for n in im: visit(n)
    return out


def write(ep):
    im, t = ep["images"], T[ep["template"]]; L = [f"# Images for {ep['slug']}", "", f"{t['title']} template, {ep.get('look', 'day')} look. {len(im)} images.", "", "1. Open Gemini and pick the image model (Nano Banana).", "2. Make them in the order below. Each one marked **edit** starts from an earlier image: upload that image first, then paste the prompt.", "3. Download at full size. Save as `images/1.png`, `images/2.png` and so on. The number matters, the file type does not.", "4. Reject an image if a wall bends, a window melts, writing appears, or the camera moved in an edit.", ""]
    for n in order(im):
        q = im[n]; base = q.get("pair_of"); L += [f"## {n}" + (f" (edit of {base})" if base else ""), ""]
        if base: L += [f"Upload `images/{base}` and paste:", "", "```", f"Edit this photo. {q['prompt']}. Keep the camera position, lens, framing, horizon and every building edge exactly where they are. Change only what I described. Vertical 9:16, photorealistic, no text.", "```", "", "The two pictures get blended on screen, so nothing that stays may move. If it moved, ask: \"Same edit, but do not move the camera at all.\"", ""]
        else: L += ["```", f"{q['prompt']}. " + (f"Framing: {q['frame']}. " if q.get("frame") else "") + f"{LIGHT[ep.get('look', 'day')].capitalize()} unless the scene says otherwise. {STYLE[ep['template']].capitalize()}. {RULES}", "```", ""]
    return "\n".join(L) + "\n"


def main(root):
    ep = json.loads((root / "episode.json").read_text("utf-8")); (root / "PROMPTS.md").write_text(write(ep), "utf-8"); print(f"PROMPTS.md: {len(ep['images'])} prompts, {sum('pair_of' in q for q in ep['images'].values())} are edits of an earlier image")
