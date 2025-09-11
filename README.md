# 🧵 Multimodal Dress Synthesis

## Descrizione del Progetto

Questo progetto esplora la **sintesi multimodale di abiti di alta moda** comparando un approccio multimodale diretto (tramite l'uso di **gpt-image-1**) con un approccio sequenziale non nativamente multimodale (con **GPT-4.1** per descrivere l'immagine e **DALL·E 3** per generare l'output).
L'obiettivo è creare immagini di abiti ispirati ad altri elementi visivi (oggetti, opere d'arte, paesaggi, texture), traducendo l'estetica e il mood in un nuovo capo Ferragamo.

## Struttura del progetto

- `End-to-End Multimodal Approach`:  
  Script di esempio che utilizza il modello **gpt-image-1** per modificare un'immagine di input in un'immagine finale partendo da:
  - una foto modello (`model_picture`)
  - due immagini di ispirazione (`image1`, `image2`)  
  Il prompt guida specifica la creazione di un nuovo abito astratto ispirato visivamente, rispettando pose, proporzioni e sfondo originali.
  Non essendo ancora disponibile l'SDK python attualmente si effettua una chiamata post al servizio di image edit.

- `Hybrid Approach`:  
  Estende il flusso multimodale includendo **GPT-4.1-mini** per interpretare e riformulare la richiesta in un prompt raffinato da fornire a **DALL·E 3**.  
  Consente una maggiore astrazione e controllo semantico nella generazione dell’immagine.

## Tecnologie utilizzate

- **GPT-4.1-mini**: per la comprensione e trasformazione testuale multimodale.
- **DALL·E 3**: per alternative generazioni visive.
- **gpt-image-1**: modello multimodale utilizzato per creare immagini editoriali.

## Architettura Funzionale

1. L’utente fornisce:
   - un'immagine originale del modello (foto prodotto Ferragamo)
   - due immagini d’ispirazione visiva
2. Il prompt include istruzioni astratte per la trasformazione dell’abito.
3. Il modello genera una nuova immagine mantenendo:
   - lo sfondo originale
   - la posa del soggetto
   - il realismo visivo
4. Viene prodotto un output adatto a scopi editoriali.


## 🔐 Variabili d'Ambiente (.env)

Per eseguire correttamente gli script, è necessario configurare le seguenti variabili d'ambiente nel file `.env`:

```env
AZURE_OPENAI_API_KEY_GPT41=...         # Chiave API per accedere al modello GPT-4.1-mini
AZURE_OPENAI_API_KEY_DALLE3=...        # Chiave API per accedere a DALL·E 3
AZURE_OPENAI_API_KEY_GPT_IMAGE1=...    # Chiave API per accedere al modello gpt-image-1
AZURE_OPENAI_ENDPOINT=...              # Endpoint principale di Azure OpenAI
AZURE_OPENAI_ENDPOINT_GPT_IMAGE1=...   # Endpoint specifico per gpt-image-1 (West US 3)
AZURE_OPENAI_ENDPOINT_DALLE3=...       # Endpoint specifico per DALL·E 3 (Australia East)
```

## Note tecniche

- Il parametro `temperature` non è disponibile per controllare la creatività del modello con 
- Per gpt-image-1 e DALL-E 3 è solo disponibile REST API per interrogare rispettivamente il metodo edit e image generation 
- È importante evitare che il colore del vestito sia simile allo sfondo originale, per non perdere definizione.
