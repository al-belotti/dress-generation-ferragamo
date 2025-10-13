import os, base64, requests
from contextlib import ExitStack
from dotenv import load_dotenv
from openai import AzureOpenAI
import json

# Nella variabile d'ambiente viene inserito il campo API_KEY con la chiave d'accesso
load_dotenv(override=True)

# ── Azure config ────────────────────────────────────────────────────────────────
API_KEY      = os.environ["AZURE_OPENAI_API_KEY_GPT_IMAGE1"]
ENDPOINT     = os.environ["AZURE_OPENAI_ENDPOINT_GPT_IMAGE1"]          # e.g. https://<resource>.openai.azure.com
DEPLOYMENT   = "gpt-image-1"                                           # your deployment name
API_VERSION  = "2025-04-01-preview"
URL = f"https://mbiv-mbkgzlb5-westus3.cognitiveservices.azure.com/openai/deployments/gpt-image-1/images/edits?api-version=2025-04-01-preview"



# Funzione per decodificare l'immagine
def encode_image(image_file):
    return base64.b64encode(image_file.read()).decode('utf-8')


# Funzione per creare i parametri da passare alla completion
def completion_params(message, image_list, df):

    params = {}

    # ── Build multipart‑form request & send ────────────────────────────────────────
    params['headers'] = {
        "api-key": API_KEY}                 # <‑‑ correct auth header for Azure

    with ExitStack() as stack:

        params['files'] = [
            (
                "image[]",
                (
                    p.name,
                    (p.seek(0) or p),
                    p.type,
                ),
            )
            for p in image_list
        ]

        # add a mask if you need one
        # mask_file = stack.enter_context(open("mask.png", "rb"))
        # files.append(("mask", ("mask.png", mask_file, "image/png")))

        params['data'] = {
            "prompt": message,
            "model": "gpt-image-1",   # optional but explicit
            "size": str(df.loc[1, "Value"]),      # add any edit‑specific parameters you need
            "n": int(df.loc[2, "Value"]),  # cambiare con n != 1 run
            "quality": df.loc[0, "Value"]
        }
        
        return params

# Funzione per impacchettare la domanda (dato un dataframe di url) da inviare alla completion, effettuare la chiamata e restituire il messaggio di risposta
def analyze_image(uploaded_files, df,  user_input):

    if user_input is not None:
        print(type(user_input))
        prompt =  user_input
    else:
        # load the prompt
        file_path = "./prompt.txt"
        with open(file_path, "r", encoding="utf-8") as file:
            prompt = file.read()

    #quality = "high" if df.iloc[i]["high_quality"] else "low"

    params = completion_params(prompt, uploaded_files, df)

    resp = requests.post(URL, headers=params['headers'], files=params['files'], data=params['data'])


    if resp.ok:
        b64_list = [item["b64_json"] for item in resp.json()["data"]]
        decoded_images = [base64.b64decode(b64_str) for b64_str in b64_list]
        return decoded_images
    else:
        return resp.text
    

def analyze_image_gpt41(uploaded_files, df, user_input):

    if user_input is not None:
        prompt =  user_input

    else:
        # load the prompt
        file_path = "./prompt_dalle.txt"
        with open(file_path, "r", encoding="utf-8") as file:
            prompt = file.read()

    client_gpt = AzureOpenAI(
        api_version="2024-12-01-preview",  
        api_key=os.environ["AZURE_OPENAI_API_KEY_GPT41"],  
        azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT']
    )

    images_desc = []
    for p in uploaded_files:
        image_path = (p.seek(0) or p)

        try:
            base64_image = encode_image(image_path)
            response = client_gpt.chat.completions.create(
                model="gpt-4.1-mini",  # Replace with your deployed model name if using Azure
                messages=[
                    {
                        "role": "user",
                        "content": [
                            { "type": "text", "text": "Describe this image as best as possible." },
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
            images_desc.append((p.name, response.choices[0].message.content))
        except Exception as e:
            print(f"Errore con il file {p.name}: {e}")

    descriptions = [f"{img}: {desc}" for img, desc in images_desc]
    print(descriptions)
    prompt=prompt.replace("<joined_descriptions1>", descriptions[0])
    prompt=prompt.replace("<joined_descriptions2>", descriptions[1])
    prompt=prompt.replace("<joined_descriptions3>", descriptions[2])


 
    
    endpoint = os.environ['AZURE_OPENAI_ENDPOINT_DALLE3']
    api_key = os.environ["AZURE_OPENAI_API_KEY_DALLE3"]
        
    headers = {
        "Content-Type": "application/json",
        "api-key": api_key
    }

    payload = {
        "prompt": prompt,
        "size": str(df.loc[1, "Value"]),
        "quality": df.loc[0, "Value"],
        "n": 1
    }

    response = requests.post(endpoint, headers=headers, json=payload)
    json_response = response.json()
    # json_response = json.loads(result.model_dump_json())

    if "data" in json_response:
        try:
            urls = [item["url"] for item in json_response["data"] if item.get("url")]
            decoded_images = []
            for url in urls:
                resp = requests.get(url)
                if resp.ok:
                    decoded_images.append(resp.content)
                else:
                    raise ValueError(f"Failed to download image from URL: {url}")
            return decoded_images
        except Exception as e:
            return f"Decoding error: {e}"
    else:
        return json_response