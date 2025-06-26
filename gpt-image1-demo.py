import os, base64, mimetypes, requests
from contextlib import ExitStack
from dotenv import load_dotenv

load_dotenv(override=True)

# ── Azure config ────────────────────────────────────────────────────────────────
API_KEY      = os.environ["AZURE_OPENAI_API_KEY_GPT_IMAGE1"]
ENDPOINT     = os.environ["AZURE_OPENAI_ENDPOINT_GPT_IMAGE1"]          # e.g. https://<resource>.openai.azure.com
DEPLOYMENT   = "gpt-image-1"                                           # your deployment name
API_VERSION  = "2025-04-01-preview"

URL = f"https://mbiv-mbkgzlb5-westus3.cognitiveservices.azure.com/openai/deployments/gpt-image-1/images/edits?api-version=2025-04-01-preview"

# ── Gather up to 16 source images ──────────────────────────────────────────────
SRC_FOLDER = r"C:/Users/al.belotti/reply/use cases/dress-generation-ferragamo/GPTImageCreation/images/src/test6"
VALID_EXT  = {".jpg", ".jpeg", ".png", ".webp"}

img_paths = [
    os.path.join(SRC_FOLDER, f)
    for f in os.listdir(SRC_FOLDER)
    if os.path.splitext(f)[1].lower() in VALID_EXT
][:16]                                         # Azure limit is 16 images

prompt_text1 = ("""
          
    Your task is to edit the **MODEL PICTURE** using the style and colors taken from **IMAGE1** and **IMAGE2**.
    You receive these three images in input:
    - **MODEL PICTURE**: a picture of a model in a Ferragamo fashion show
    - **IMAGE1**: image of an object or landscape 
    - **IMAGE2**: image of an object or landscape 
    
    Use the creativity for editing the Ferragamo model dress in the **OUTPUT_PICTURE** following these **mandatory rules**:
    - the background has to be the same as in the **MODEL PICTURE**
    - the model dress doesn't have to include any representation of **IMAGE1** and **IMAGE2**
    - the **dress style** has to be an **abstraction** of the vibes, colours, texture seen in the objects or landscapes of **IMAGE1** and **IMAGE2**
                
"""
)

prompt_text = """
Create an editorial-quality *OUTPUT_PICTURE* by redesigning the exact subject found in *model_picture* in a luxury Ferragamo style, using 
abstract inspiration drawn from the visual characteristics of *image1* and *image2*.

The redesign must not include any literal or direct representation of *image1* or *image2*. Instead, incorporate abstract 
references to their mood, texture, color palette, or geometry.

### Input Parameters:
 
* **model\_picture**: Original image of a Ferragamo product.
* **image1**: Reference image of an object or landscape providing stylistic inspiration.
* **image2**: Secondary reference image providing additional stylistic inspiration.
 
### Output Specifications:
 
**Mandatory Requirements:**
 
1. **Background:**
 
   * If *model\_picture* is used, preserve the exact original background without any modifications.
 
2. **Model & Pose (if applicable):**
 
   * Following *model\_picture*, keep the original pose, proportions, lighting, and shadows unchanged.
   * Modifications are restricted exclusively to the dress and optional accessories.
 
3. **Design Focus (Dress or Object):**

   * in **model\_picture**: Create a luxury Ferragamo-style product incorporating abstract elements and mood inspired by *image1* and *image2*.
   * Geometry and color palette must be strongly evident, while still abstract, inspired directly from the reference images.
   * Do **not** directly replicate specific objects or scenes; rather, utilize their abstracted visual elements to create a Ferragamo-style interpretation.
   * Ensure the output reflects Ferragamo’s signature aesthetic of modern elegance, artistic sophistication, and luxury craftsmanship.
 
4. **Stylistic Approach:**
 
   * Utilize abstract visual elements such as gradients, textures, patterns, and material finishes inspired by *image1* and *image2*.
   * Convey the mood and aesthetic of the reference images through high-fashion or high-design detailing like layering, intricate construction, refined materiality, and sculptural composition.
 
5. **Accessories (Optional for Fashion):**
 
   * Accessories like belts, jewelry, or gloves can be added only if they harmonize conceptually with the abstract mood, colors, or textures derived from *image1* and *image2*.
   * Accessories must align seamlessly with Ferragamo’s refined style without overshadowing the primary focus on the dress.
 
6. **Output Integrity:**
 
   * Maintain the original image’s resolution, lighting consistency, realism, and overall quality.
   * No additional background alterations or new elements are permitted for fashion-based outputs.
   * For object-only designs, ensure photographic realism and adherence to editorial standards.
 
### Deliverable:
 
* A high-quality, editorial-ready *OUTPUT\_PICTURE* showcasing either a Ferragamo-style inspired by abstracted stylistic elements from *image1* and *image2* without changing the 
subject you find in **model\_picture**.
"""


# ── Build multipart‑form request & send ────────────────────────────────────────
headers = {"api-key": API_KEY}                 # <‑‑ correct auth header for Azure

with ExitStack() as stack:
    files = [
        (
            "image[]",
            (
                os.path.basename(p),
                stack.enter_context(open(p, "rb")),
                mimetypes.guess_type(p)[0] or "application/octet-stream",
            ),
        )
        for p in img_paths
    ]

    # add a mask if you need one
    # mask_file = stack.enter_context(open("mask.png", "rb"))
    # files.append(("mask", ("mask.png", mask_file, "image/png")))

    data = {
        "prompt": prompt_text,
        "model": "gpt-image-1",   # optional but explicit
        "size": "1024x1536",      # add any edit‑specific parameters you need
        "n": 1,  # cambiare con n != 1 run
        "quality": "high"
    }

    resp = requests.post(URL, headers=headers, files=files, data=data)

# ── Handle response ────────────────────────────────────────────────────────────
if resp.ok:
    b64 = resp.json()["data"][0]["b64_json"]
    with open(r"C:/Users/al.belotti/reply/use cases/dress-generation-ferragamo/GPTImageCreation/images/src/edited_image6.png", "wb") as out:
        out.write(base64.b64decode(b64))
    print("✅  Image saved to edited_image.png")
else:
    print(f"❌  {resp.status_code}\n{resp.text}")

