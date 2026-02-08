import streamlit as st
import google.generativeai as genai
import json
import re
from algo_engine import AntigravityRanker

# --- AYARLAR ---
st.set_page_config(page_title="Antigravity Pro", page_icon="🚀", layout="wide")

# API KEY GİRİŞİ
st.sidebar.title("⚙️ Ayarlar")
api_key = st.sidebar.text_input("Gemini API Key", type="password")
st.sidebar.info("💡 İpucu: Kopyala ikonuna tıklayarak metinleri alabilirsin.")

# --- STİL (CSS) ---
st.markdown("""
<style>
    .stTextArea textarea { background-color: #0e1117; color: #ffffff; border-radius: 10px; }
    .metric-card { background-color: #1e2127; padding: 20px; border-radius: 10px; border: 1px solid #333; margin-bottom: 10px; height: 100%; }
    .high-score { color: #00ff00; }
    .medium-score { color: #ffa500; }
    .low-score { color: #ff0000; }
    /* Kod bloklarını özelleştirme */
    .stCodeBlock { margin-top: -10px; }
</style>
""", unsafe_allow_html=True)

# --- GEMINI FONKSİYONU ---
def generate_variations_gemini(api_key, user_text):
    try:
        genai.configure(api_key=api_key)
        
        target_model_name = "models/gemini-1.5-flash"
        try:
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    if 'gemini' in m.name:
                        target_model_name = m.name
                        break
        except Exception:
            pass

        model = genai.GenerativeModel(target_model_name)

        prompt = f"""
        Sen "Antigravity Engine"sin. Görevin, verilen metni Twitter/X algoritmasına göre optimize etmektir.
        
        GÖREV 1: Aşağıdaki metni 3 farklı viral formatta yeniden yaz (Türkçe):
        1. Discussion Starter (Soru soran, tartışma başlatan)
        2. Story/Hook (Merak uyandıran hikaye girişi)
        3. Value List (Madde işaretli, öğretici liste)
        
        GÖREV 2: Bu tweetlerin ana fikrini görselleştirecek, Midjourney veya DALL-E gibi yapay zekalarda kullanılmak üzere detaylı, sinematik bir "Image Prompt" (Görsel Tarifi) yaz. Bu tarif İNGİLİZCE olmalı.
        
        HAM METİN: "{user_text}"
        
        ÇIKTI FORMATI (SADECE JSON):
        {{
            "variations": [
                {{"type": "Discussion Starter", "text": "..."}},
                {{"type": "Story/Hook", "text": "..."}},
                {{"type": "Value List", "text": "..."}}
            ],
            "image_prompt": "..."
        }}
        """

        response = model.generate_content(prompt)
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        start_index = clean_text.find('{')
        end_index = clean_text.rfind('}') + 1
        if start_index != -1 and end_index != -1:
             clean_text = clean_text[start_index:end_index]
             
        return json.loads(clean_text)
        
    except Exception as e:
        st.error(f"Hata: {str(e)}")
        return None

# --- ARAYÜZ ---
st.title("🚀 Antigravity (Pro)")
st.markdown("### Algoritmik Tweet ve Görsel Optimize Edici")

col1, col2 = st.columns([2, 1])

with col1:
    user_input = st.text_area("Fikrini buraya yaz...", height=150, placeholder="Örn: Yazılım öğrenmek zor ama bence herkes yapabilir...")
    
    if st.button("Optimize Et ✨", type="primary"):
        if not api_key:
            st.warning("⚠️ Lütfen sol menüden Gemini API Key giriniz.")
        elif not user_input:
            st.warning("⚠️ Lütfen bir metin giriniz.")
        else:
            with st.spinner("Motorlar çalışıyor..."):
                result_json = generate_variations_gemini(api_key, user_input)
                
                if result_json:
                    ranker = AntigravityRanker()
                    
                    st.markdown("---")
                    st.subheader("📝 Metin Varyasyonları")
                    cols = st.columns(3)
                    
                    for i, var in enumerate(result_json.get('variations', [])):
                        score, feats = ranker.predict_score(var['text'])
                        color_class = "high-score" if score > 75 else "medium-score" if score > 50 else "low-score"
                        
                        with cols[i]:
                            # Kart Görünümü
                            st.markdown(f"""
                            <div class="metric-card">
                                <h4>{var['type']}</h4>
                                <h2 class="{color_class}">{int(score)}/100</h2>
                                <small>Viral Potansiyel</small>
                            </div>
                            """, unsafe_allow_html=True)
                            # Kopyalama Alanı
                            st.code(var['text'], language="text")

                    st.markdown("---")
                    st.subheader("🎨 Görsel Önerisi")
                    st.info("Midjourney / DALL-E için Prompt:")
                    st.code(result_json.get("image_prompt", "Bulunamadı"), language="text")

with col2:
    st.success("✅ Sistem Hazır")
    st.markdown("""
    **Nasıl Kullanılır?**
    1. Fikrini yaz ve butona bas.
    2. En yüksek puanlı metni sağ üstteki ikonla kopyala.
    3. Görsel prompt'unu Midjourney'e yapıştır.
    """)