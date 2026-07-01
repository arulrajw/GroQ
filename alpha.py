import streamlit as st
import os
import urllib.parse
import requests
import re
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# --- Load environment variables ---
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# --- Page setup ---
st.set_page_config(
    page_title="Visionary AI - Chat & Image Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom Premium CSS ---
st.markdown("""
<style>
    /* Google Fonts import */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Space+Grotesk:wght@400;500;700&display=swap');
    
    /* Base Font Override */
    html, body, [class*="css"], .stApp {
        font-family: 'Space Grotesk', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
    }

    /* Slick Dark Mode Gradient Background */
    .stApp {
    margin: 0;
    min-height: 100vh;

    background: linear-gradient(
        -45deg,
        #ff0080,
        #ff8c00,
        #ffee00,
        #00ff87,
        #00c3ff,
        #4d6dff,
        #9d4dff,
        #ff0080
    );

    background-size: 500% 500%;
    animation: rainbow 3s ease-in-out infinite;
}

@keyframes rainbow {
    0% {
        background-position: 0% 50%;
    }
    50% {
        background-position: 100% 50%;
    }
    100% {
        background-position: 0% 50%;
    }
}        
    
    /* Hide Default Header & Footer */
    header, footer {
        visibility: hidden;
    }

    /* Main Title Styling */
    .main-title {
        font-size: 3rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #a78bfa, #ec4899, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 5px;
        padding-top: 10px;
    }
    
    .subtitle {
        text-align: center;
        color: #a1a1aa;
        font-size: 1.1rem;
        margin-bottom: 30px;
    }

    /* Tab Custom Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        justify-content: center;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: rgba(255, 255, 255, 0.02);
        border-radius: 8px 8px 0px 0px;
        padding: 0px 24px;
        font-size: 1rem;
        font-weight: 600;
        color: #a1a1aa;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-bottom: none;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff;
        background-color: rgba(255, 255, 255, 0.05);
    }

    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
        background-color: rgba(139, 92, 246, 0.15) !important;
        border-top: 2px solid #8b5cf6 !important;
    }
    
    /* Styled Chat Bubble Container */
    .chat-bubble-container {
        display: flex;
        flex-direction: column;
        gap: 15px;
        padding: 10px;
    }

    /* Glassmorphism Chat Bubble styling */
    .chat-bubble {
        padding: 18px 22px;
        border-radius: 16px;
        margin-bottom: 8px;
        line-height: 1.6;
        font-size: 1.05rem;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(5px);
        -webkit-backdrop-filter: blur(5px);
        transition: all 0.2s ease-in-out;
    }
    
    .chat-bubble-user {
        background-color: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.25);
        margin-left: 20%;
        border-bottom-right-radius: 4px;
    }
    
    .chat-bubble-assistant {
        background-color: rgba(139, 92, 246, 0.08);
        border: 1px solid rgba(139, 92, 246, 0.2);
        margin-right: 20%;
        border-bottom-left-radius: 4px;
        border-left: 4px solid #8b5cf6;
    }

    /* Custom Input Bar */
    .stChatInput {
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        background-color: rgba(15, 15, 25, 0.8) !important;
    }

    /* Sidebar Glassmorphism Card styling */
    .stSidebar {
        background-color: rgba(10, 10, 15, 0.9) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    
    /* Sidebar Image Styling */
    .sidebar-img-container {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
    }
    
    /* Image generation wrapper styling */
    .image-gen-card {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 20px;
        margin-top: 15px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    .image-gen-prompt-text {
        font-style: italic;
        color: #c084fc;
        font-weight: 500;
    }

    /* Buttons styling */
    .stButton>button {
        background: linear-gradient(135deg, #8b5cf6, #3b82f6);
        color: white;
        border: none;
        padding: 10px 24px;
        font-weight: 600;
        border-radius: 8px;
        transition: transform 0.2s, box-shadow 0.2s;
        box-shadow: 0 4px 14px rgba(139, 92, 246, 0.3);
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.5);
        background: linear-gradient(135deg, #a78bfa, #60a5fa);
    }
    .stButton>button:active {
        transform: translateY(0);
    }
</style>
""", unsafe_allow_html=True)

# --- Title Header ---
st.markdown("<h1 class='main-title'>Visionary AI Suite</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Llama-3.3 Intelligence Coupled with Instant High-Fidelity Image Generation</p>", unsafe_allow_html=True)

# --- Define the System Prompt ---
SYSTEM_PROMPT = """You are a helpful, smart, and creative AI assistant. 
You can carry out normal conversation, explain things, write code, and also GENERATE IMAGES.

CRITICAL INSTRUCTION FOR IMAGES:
If the user asks you to draw, create, design, or generate any kind of image, picture, photo, painting, cartoon, layout, or artwork, you MUST respond by outputting a special image tag in this format:
[IMAGE: <detailed prompt>]
Where "<detailed prompt>" is a highly detailed, descriptive text prompt optimized for Stable Diffusion / Flux. Do not include any other text, pleasantries, or explanations. Only output the exact tag. 

Example interaction:
User: "Draw a cute fluffy golden retriever puppy playing with a ball"
Response: "[IMAGE: A hyperrealistic, detailed photo of a cute fluffy golden retriever puppy playing with a red ball on a lush green lawn, golden hour lighting, depth of field]"

User: "Generate a picture of a cyberpunk city street at night"
Response: "[IMAGE: A futuristic cyberpunk city street, neon glowing billboards in pink and blue, rain slicked roads with reflections, flying cars, high detail, cinematic still]"

Make sure to always write detailed prompts inside the tag to produce high-quality images.
"""

# --- Initialize the model ---
llm = None
if api_key:
    try:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=api_key,
            temperature=0.7
        )
    except Exception as e:
        st.error(f"Error initializing ChatGroq: {str(e)}")
else:
    st.warning("⚠️ GROQ_API_KEY is missing. AI Chatbot tab is disabled. Please verify your `.env` file.")

# --- Sidebar Configuration ---
with st.sidebar:
    st.markdown("""
    <div class="sidebar-img-container">
        <img src="https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500&auto=format&fit=crop" width="100%" alt="Visual Art Banner">
    </div>
    """, unsafe_allow_html=True)
    st.markdown("### Configuration Hub")
    st.write("Welcome to the Visionary AI Studio! Access instant text completions and prompt-to-image tools.")
    
    st.divider()
    
    # Clear Chat history button
    if st.button("🧹 Clear Chat memory", use_container_width=True):
        st.session_state["messages"] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        st.success("Chat history cleared!")
        st.rerun()

    st.divider()
    st.markdown("**Powered by:**")
    st.markdown("- **Text Model:** `Llama-3.3-70b` via Groq")
    st.markdown("- **Image Engine:** `Flux/SDXL` via Pollinations AI")

# --- Tabs Implementation ---
tab_chat, tab_image = st.tabs(["💬 AI Chatbot", "🎨 Image Generator"])

# ----------------- Chatbot Tab -----------------
with tab_chat:
    # Initialize messages
    if "messages" not in st.session_state:
        st.session_state["messages"] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
    
    st.write("💬 *Have a conversation, or request images directly (e.g., 'draw a neon unicorn')!*")
    
    # Display previous messages
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state["messages"]:
            if msg["role"] == "system":
                continue
            
            with st.chat_message(msg["role"]):
                content = msg["content"]
                
                # Check for image tag
                if "[IMAGE:" in content:
                    parts = re.split(r"(\[IMAGE:[^\]]+\])", content)
                    for part in parts:
                        if part.startswith("[IMAGE:") and part.endswith("]"):
                            prompt = part[7:-1].strip()
                            st.markdown(f"🎨 **AI Art Prompt:** <span class='image-gen-prompt-text'>\"{prompt}\"</span>", unsafe_allow_html=True)
                            
                            encoded_prompt = urllib.parse.quote(prompt)
                            image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true"
                            
                            st.markdown("<div class='image-gen-card'>", unsafe_allow_html=True)
                            st.image(image_url, use_container_width=True)
                            st.markdown("</div>", unsafe_allow_html=True)
                        elif part.strip():
                            st.write(part)
                else:
                    st.write(content)
                    
    # Chat Input Box
    user_input = st.chat_input("Ask me something, or type 'draw a futuristic city'...")
    
    if user_input:
        # Display user message
        with st.chat_message("user"):
            st.write(user_input)
        st.session_state["messages"].append({"role": "user", "content": user_input})
        
        # Invoke Groq
        if llm:
            with st.spinner("Processing response..."):
                try:
                    response = llm.invoke(st.session_state["messages"])
                    bot_reply = response.content if hasattr(response, "content") else str(response)
                except Exception as e:
                    bot_reply = f"⚠️ Sorry, I encountered an error communicating with the Groq API: {str(e)}"
        else:
            bot_reply = "⚠️ The chatbot is currently unavailable. Please provide a valid `GROQ_API_KEY`."

        # Display assistant reply
        with st.chat_message("assistant"):
            if "[IMAGE:" in bot_reply:
                parts = re.split(r"(\[IMAGE:[^\]]+\])", bot_reply)
                for part in parts:
                    if part.startswith("[IMAGE:") and part.endswith("]"):
                        prompt = part[7:-1].strip()
                        st.markdown(f"🎨 **AI Art Prompt:** <span class='image-gen-prompt-text'>\"{prompt}\"</span>", unsafe_allow_html=True)
                        
                        encoded_prompt = urllib.parse.quote(prompt)
                        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true"
                        
                        st.markdown("<div class='image-gen-card'>", unsafe_allow_html=True)
                        st.image(image_url, use_container_width=True)
                        st.markdown("</div>", unsafe_allow_html=True)
                    elif part.strip():
                        st.write(part)
            else:
                st.write(bot_reply)
                
        st.session_state["messages"].append({"role": "assistant", "content": bot_reply})

# ----------------- Image Generator Tab -----------------
with tab_image:
    st.write("🎨 *Direct access to the visual model. Perfect for fine-tuning prompt components!*")
    
    col_input, col_settings = st.columns([3, 2])
    
    with col_input:
        img_prompt = st.text_area(
            "Enter Detailed Image Prompt",
            placeholder="e.g. A solitary tree under the Milky Way galaxy, photorealistic, long exposure, high contrast, vivid colors",
            height=130
        )
        
        # Style presets map
        style_modifiers = {
            "None (Use prompt only)": "",
            "Photographic": "professional photography, highly realistic, 8k resolution, depth of field, sharp focus",
            "Cinematic": "cinematic still, wide angle, dramatic key lighting, film grain, atmospheric, volumetric fog",
            "Anime / Manga": "anime digital illustration, vibrant lighting, highly detailed characters, anime key visual",
            "3D Render / Pixar style": "octane render, cute 3d clay style, vibrant pastel colors, glossy surfaces, playful character design",
            "Fantasy Art": "fantasy concept art, mythical atmosphere, digital painting, glowing highlights, intricate background",
            "Cyberpunk / Neon": "cyberpunk city style, neon lights, rain reflections, retro-futuristic, high tech low life",
            "Oil Painting": "classic textured oil painting, visible canvas texture, heavy brush strokes, classical style",
            "Watercolor": "delicate watercolor paint wash, soft paper textures, pastel hues, artistic color bleeds"
        }
        
        style_select = st.selectbox(
            "Visual Style Filter",
            options=list(style_modifiers.keys()),
            index=0
        )

    with col_settings:
        aspect_ratio = st.selectbox(
            "Aspect Ratio / Dimension Layout",
            options=["1:1 (Square - 768x768)", "16:9 (Widescreen - 1024x576)", "9:16 (Vertical - 576x1024)", "4:3 (Standard - 800x600)"],
            index=0
        )
        
        # Parse aspect ratios
        ratio_dims = {
            "1:1 (Square - 768x768)": (768, 768),
            "16:9 (Widescreen - 1024x576)": (1024, 576),
            "9:16 (Vertical - 576x1024)": (576, 1024),
            "4:3 (Standard - 800x600)": (800, 600)
        }
        width, height = ratio_dims[aspect_ratio]

        # Advanced expander
        with st.expander("⚙️ Advanced Visual Tuning"):
            neg_prompt = st.text_input(
                "Negative Prompt (Things to exclude)",
                value="blurry, distorted, low quality, bad anatomy, bad hands, text, watermark"
            )
            use_seed = st.checkbox("Control Output Seed (Keep image consistent)")
            seed_val = st.number_input("Seed Value", min_value=0, max_value=9999999, value=42, disabled=not use_seed)

    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("🚀 Render Visual Masterpiece", use_container_width=True)
    
    if generate_btn:
        if not img_prompt.strip():
            st.error("Please enter a valid text prompt for your image.")
        else:
            with st.spinner("Engaging neural renderer..."):
                # Construct the full prompt
                full_prompt = img_prompt
                modifier = style_modifiers[style_select]
                if modifier:
                    full_prompt = f"{img_prompt}, {modifier}"
                
                # Encode parameters
                encoded_prompt = urllib.parse.quote(full_prompt)
                encoded_neg = urllib.parse.quote(neg_prompt)
                
                # Build Pollinations URL
                url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
                if neg_prompt:
                    url += f"&negative={encoded_neg}"
                if use_seed:
                    url += f"&seed={seed_val}"
                
                # Fetch image bytes
                try:
                    img_response = requests.get(url, timeout=30)
                    if img_response.status_code == 200:
                        st.success("Image successfully generated!")
                        
                        # Display the image inside a glassmorphic card
                        st.markdown("<div class='image-gen-card'>", unsafe_allow_html=True)
                        st.image(img_response.content, caption=f"Prompt: {img_prompt}", use_container_width=True)
                        st.markdown("</div>", unsafe_allow_html=True)
                        
                        # Provide high resolution download button
                        st.download_button(
                            label="💾 Download Output Image",
                            data=img_response.content,
                            file_name=f"visionary_ai_{seed_val if use_seed else 'artwork'}.png",
                            mime="image/png",
                            use_container_width=True
                        )
                    else:
                        st.error(f"Render failed. API returned status code: {img_response.status_code}")
                except Exception as e:
                    st.error(f"Failed to communicate with the render engine: {str(e)}")

