
# dall-e non permette di riceve immagini dal promt tramite azue openai api
# provare con GPT-4v


from dotenv import load_dotenv
import base64
from openai import AzureOpenAI
import os
import requests
from PIL import Image
import json


load_dotenv()
client_gpt_4_1 = AzureOpenAI(
    api_version="2025-01-01-preview",  
    api_key=os.environ["AZURE_OPENAI_API_KEY_GPT41"],  
    azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT']
)
client_gpt_image_1 = AzureOpenAI(
    api_version="2025-04-01-preview",  
    api_key=os.environ["AZURE_OPENAI_API_KEY_GPT_IMAGE1"],  
    azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT_GPT_IMAGE1']
)

def encode_image_to_base64(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

images_desc = []
image_folder = "C:/Users/al.belotti/reply/dall-e3/images/src"
valid_extensions = [".jpg", ".jpeg", ".png", ".webp"]

for filename in os.listdir(image_folder):
    if any(filename.lower().endswith(ext) for ext in valid_extensions):
        image_path = os.path.join(image_folder, filename)
        try:
            base64_image = encode_image_to_base64(image_path)
            response = client_gpt_4_1.chat.completions.create(
                model="gpt-4.1-mini",  # Replace with your deployed model name if using Azure
                messages=[
                    {
                        "role": "user",
                        "content": [
                            { "type": "text", "text": \
                            "Redesign the dress worn by the model in the first image by blending design elements, textures, "
                            "and styling cues from the other two reference images. Preserve the original model's pose, body structure, "
                            "and general silhouette, but transform the fabric, cut, and visual style of the dress to including "
                            "the aesthetics, patterns, and artistic flair seen in the two input pictures style. Don't include the "
                            "objects seen in pictures but generate a texture from them." },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=300
            )
            images_desc.append((filename, response.choices[0].message.content))
        except Exception as e:
            print(f"Errore con il file {filename}: {e}")

#print(images_desc)



descriptions = [f"{img}: {desc}" for img, desc in images_desc]


# Join descriptions into a single string separated by commas
joined_descriptions = ", ".join(descriptions)
print(joined_descriptions)

# Construct the prompt with the joined descriptions inserted at the right place
result = client_gpt_image_1.images.generate(
    model="gpt-image-1", # the name of your DALL-E 3 deployment
    prompt="Redesign the dress worn by the model in the first image by blending design elements, textures, "
    "and styling cues from the other two reference images. Preserve the original model's pose, body structure, "
    "and general silhouette, but transform the fabric, cut, and visual style of the dress to including the aesthetics, "
    "patterns, and artistic flair seen in the style following picture descriptions: " + joined_descriptions + ". Don't include the "
    "objects seen in pictures but generate a texture from them. "
    "The result should look like a fashion-forward meshup — elegant, high-end, and editorial. Include the o",
    n=1
)

json_response = json.loads(result.model_dump_json())

# Set the directory for the stored image
image_dir = os.path.join(os.curdir, 'images')

# If the directory doesn't exist, create it
if not os.path.isdir(image_dir):
    os.mkdir(image_dir)

# Initialize the image path (note the filetype should be png)
image_path = os.path.join(image_dir, 'generated_image.png')

# Retrieve the generated image
image_url = json_response["data"][0]["url"]  # extract image URL from response
generated_image = requests.get(image_url).content  # download the image
with open(image_path, "wb") as image_file:
    image_file.write(generated_image)

# Display the image in the default image viewer
image = Image.open(image_path)
image.show()