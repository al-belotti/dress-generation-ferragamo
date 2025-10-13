from utility import analyze_image, analyze_image_gpt41
import streamlit as st
import pandas as pd
from io import BytesIO
from PIL import Image
import math

# Configurazioni della pagina
st.set_page_config(
    page_title="Ferragamo dress generation",
    page_icon="./immagini/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)
# Menù di sinistra
#sidebar = st.sidebar.caption("Menù")

# Divisione in colonne per mostrare logo e titolo al centro
col1, col2, col3 = st.columns([1,1,1])
with col2:
  # st.markdown("<h2 style='text-align: center; color: black;'>Ferragamo dress generation</h2>", unsafe_allow_html=True)
  st.image("./immagini/Ferragamo-logo.png", caption="Multimodal Image Generation", use_container_width=True)



image_input_method = 'Upload Image'
if image_input_method == 'Upload Image':
  
  col_uploader, col_table = st.columns([1, 1])

  
  st.subheader("Model Settings", 'text-align: center')

  # Create two columns for label and selectbox alignment
  col1A, col1B, col2 = st.columns([1, 1, 2])
  with col1A:
      st.markdown(f"**GPT-image-1**", unsafe_allow_html=True)
      qualityA = st.selectbox(label="Output Quality", options=["high", "medium", "low"], key="qualityA")
      sizeA = st.selectbox(label="Output Size", options=["1024x1024", "1024x1536", "1536x1024"], key="sizeA")
      nA = st.slider("Number of Generated Images", min_value=1, max_value=10, value=1, key="nA")

      data_editA = pd.DataFrame({
          "Setting": ["Output Quality", "Output Size", "Number of Images"],
          "Value": [qualityA, sizeA, nA]
      })

      # Display editable table (if you want to allow editing)
      # data_edit = st.data_editor(settings_df, num_rows="fixed", hide_index=True)

  with col1B:
      st.markdown(f"**GPT-4.1-mini + DALL-E 3**", unsafe_allow_html=True)
      qualityB = st.selectbox(label="Output Quality", options=["hd", "standard"], key="qualityB")
      sizeB = st.selectbox(label="Output Size", options=["1024x1024", "1024x1792", "1792x1024"], key="sizeB")
      # nB = st.slider("Number Generated Images", min_value=1, max_value=10, value=1, key="nB")

      data_editB = pd.DataFrame({
          "Setting": ["Output Quality", "Output Size"],
          "Value": [qualityB, sizeB]
      })

  with col2:
    st.markdown(f"**Images upload**", unsafe_allow_html=True)
    uploaded_files = st.file_uploader("Upload one or more files", 
    type=["png", "jpg", "jpeg"], 
    accept_multiple_files=True, 
    key="uploader_key", 
    help="Upload one or more files to ask for a question",
    disabled=False, label_visibility="hidden")

    # use_custom_prompt = st.toggle("Input a custom prompt", key="prompt")
    # user_input = st.chat_input("Type your message here...")

    # if use_custom_prompt and user_input:
       
    #   st.write(f"👉 Hai scritto: {user_input}")

    # if st.toggle("Input a custom prompt", key="prompt"):
    #   user_input = st.chat_input("Type your message here...")
    # else:
    #   user_input = None

    
    user_input = None
    st.session_state.user_input = user_input

       
  st.subheader("Prompt Analysis")

  if st.toggle("Show the predefined prompt", key="predefined prompt"):
      # Load prompt from file
      with open("./prompt_UI.txt", "r", encoding="utf-8") as f:
        prompt_text = f.read()
      st.markdown(f"**GPT-image-1**", unsafe_allow_html=True)
      st.markdown(
        f"""
        <div style="border:1px solid #ddd; padding:10px; border-radius:5px; 
                    background-color:#f9f9f9; font-size:8px; font-family:monospace; 
                    white-space:pre-wrap; line-height:0.7;">

            {prompt_text}
        </div>
        """,
        unsafe_allow_html=True
    )
      
      with open("./prompt_dalle.txt", "r", encoding="utf-8") as f:
        prompt_text = f.read()
      st.markdown(f"**DALL-E 3**", unsafe_allow_html=True)
      st.markdown(
        f"""
        <div style="border:1px solid #ddd; padding:10px; border-radius:5px; 
                    background-color:#f9f9f9; font-size:8px; font-family:monospace; 
                    white-space:pre-wrap; line-height:1.2;">

            {prompt_text}
        </div>
        """,
        unsafe_allow_html=True
    )


  col_spacer, col_container1, col_spacer, col_container2A, col_container2B = st.columns([1,3, 1, 3,3])  # adjust proportions as needed
  if uploaded_files:
    # Dopo il caricamento dei file verrà mostrata la tabella dove poter editare il campo "high_quality"
    # campo posto a True/selezionato se si vuole utilizzare la modalità ad alta qualità


    col1, col2, col3 = st.columns([1, 1, 1])
    uploaded_files[0].seek(0)
    sorted_files = sorted(uploaded_files, key=lambda f: f.name.lower())

    img1 = Image.open(sorted_files[0])
    img2 = Image.open(sorted_files[1])
    img3 = Image.open(sorted_files[2])
    img1_width, img1_height = img1.size
    img_width = 180

    st.markdown(
        """
        <style>
        .limited-width {
            max-width: 50px;  /* limit width */
            margin: 0 auto;    /* center horizontally */
            border: 1px solid #ddd;
            padding: 10px;
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with col_spacer:
        # This is just an empty small column to create spacing
        pass
    
    with col_container1:
      st.markdown(f"**Input images**", unsafe_allow_html=True)       
      col1, col2 = st.columns(2)
      with col1:
        
        st.image(img1, width=img_width)
      with col2:
        st.image(img2, width=img_width)
        st.image(img3, width=img_width)

  
  
    with col_spacer:
        # This is just an empty small column to create spacing
        pass
  
    # with col_container2A: 
    #   if st.button("Generate image with GPT-image-1"):
    #     with st.container():
    #       st.markdown(f"**Generated image with gpt-image-1**", unsafe_allow_html=True)

    #       outputs = analyze_image(uploaded_files, data_editA, user_input)
    #       # outputs = []
    #       try:
    #           # Dynamically create columns based on number of outputs
    #           cols = st.columns(len(outputs))
    #           for i, (col, image_bytes) in enumerate(zip(cols, outputs)):
    #               with col:
    #                   st.image(image_bytes, use_container_width =True)
    #       except Exception as e:
    #           st.error(f"Error: {outputs}")

    # with col_container2B:
    #   if st.button("Generate image with DALL-E 3"):
    #     with st.container():
    #       st.markdown(f"**Generated image with gpt-4.1-mini + Dall-e3**", unsafe_allow_html=True)
    #       outputs = analyze_image_gpt41(sorted_files, data_editB,  user_input)

    #       try:
    #           # Dynamically create columns based on number of outputs
    #           cols = st.columns(len(outputs))
    #           for i, (col, image_bytes) in enumerate(zip(cols, outputs)):
    #               with col:
    #                   st.image(image_bytes, use_container_width =True)
    #       except Exception as e:
    #           st.error(f"Error: {outputs}")

  import streamlit as st

# --- Initialize state ---
if "outputs_gpt" not in st.session_state:
    st.session_state["outputs_gpt"] = []
if "outputs_dalle" not in st.session_state:
    st.session_state["outputs_dalle"] = []

col1, col2 = st.columns(2)

# --- GPT-image-1 button + results ---
with col_container2A:
    if st.button("Generate image with GPT-image-1") and st.image is not None:
        outputs = analyze_image(uploaded_files, data_editA, st.session_state.user_input)
        st.session_state["outputs_gpt"] = outputs

    if st.session_state["outputs_gpt"]:
        st.markdown("**Generated image with gpt-image-1**")
        for img in st.session_state["outputs_gpt"]:
            st.image(img, use_container_width=True)

# --- DALL·E button + results ---
with col_container2B:
    if st.button("Generate image with DALL·E 3"):
        outputs = analyze_image_gpt41(sorted_files, data_editB, st.session_state.user_input)
        st.session_state["outputs_dalle"] = outputs

    if st.session_state["outputs_dalle"]:
        st.markdown("**Generated image with DALL·E 3**")
        for img in st.session_state["outputs_dalle"]:
            st.image(img, use_container_width=True)



    with col_spacer:
        # This is just an empty small column to create spacing
        pass