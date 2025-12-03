import streamlit as st
import google.generativeai as genai
import json
import pandas as pd

st.set_page_config(page_title="Learn Chinese From Passage", page_icon="🇨🇳")

st.markdown("""
    <style>
    .stApp 
    {
        font-family: sans-serif;
        font-color: #FFFFFF;             
    }
            
    .stTextArea textarea {
        background-color: #FFFFFF;  
        color: #333333;  
        border: 2px solid #d63031; /* เปลี่ยนสีขอบเป็นโทนแดงจีน */
        border-radius: 8px;  
        padding: 10px;  
        font-size: 16px; 
    }
            
    .stTextArea label {
        color: #FFFFFF; 
        font-size: 18px;  
        font-weight: bold;  
    }  
       

    .main-title {
        color: #FFFFFF;
        text-align: center;
        font-size: 48px;
        margin-bottom: 20px;
    }
    .description {
        text-align: center;
        color: #FFFFFF;
        margin-bottom: 40px;
        font-size: 18px;
    }
    .input-area textarea {
        font-size: 16px;
    }
    .output-section {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
        padding: 20px;
        margin-top: 20px;
    }
    .response-title {
        color: #FFFFFF;
        font-weight: bold;
    }
            
    .stButton > button {
        background-color: #FFFFFF;  
        color: #0e1117; 
        border-radius: 8px; 
        font-size: 16px; 
        padding: 10px 20px;  
        border-color: #ff7675;
    }
    .stButton > button:hover {
        background-color: #d63031; 
        color: #FFFFFF; 
        border-color: white;
        
    }

    </style>
""", unsafe_allow_html=True)


user_api_key = st.sidebar.text_input("🔑 Enter your Gemini API key", type="password")
st.sidebar.markdown("💡You can get your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).")


st.markdown('<h1 class="main-title">Learn Chinese From Passage</h1>', unsafe_allow_html=True)
st.markdown('<p class="description">Input a Chinese passage to get its Thai translation and interesting Chinese words.</p>', unsafe_allow_html=True)


st.markdown('<div class="input-area">', unsafe_allow_html=True)
user_input = st.text_area("📩 Enter your Chinese passage below:", "在此输入您的中文段落")    

if st.button('Submit ✨'):
    if not user_api_key:
        st.error("⚠️ Please enter your Gemini API key to proceed.")
    else:
        try:
            genai.configure(api_key=user_api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')

            prompt = """Act as an AI Chinese Teacher. You will receive a 
                        passage and you should translate it into Thai. Then list some interesting words from that passage.
                        
                        Return me a raw JSON object (do not include markdown ```json block) that has 3 fields :
                        1. "Thai translation" - the Thai message that translate form the Chinese message
                        2. "Words" - the list of interesting words from message, in this field each word will have 7 fields :
                        - "Vocabulary" - Chinese vocabulary (Hanzi)
                        - "Pinyin" - the Pinyin of that word with tone marks
                        - "Part of Speech" - the part of speech of that words such as Verb, Noun, Adv, Adj
                        - "Meaning" - Meaning of that word in Thai
                        - "Synonym" - A synonym of that word if it does not have put '-' instead
                        - "Antonym" - An antonym of that word, if it does not have put '-' instead
                        - "Level" - Which HSK level the word is (e.g., HSK 1 to HSK 6 or HSK 7-9)

                        3. "Exams" - make a list of fill-in exams from interesting words in passage. Each exam has only one sentence and be not choice exam in this field, it contains 2 fields :
                        - "Exam" - A fill-in exam sentence in Chinese (use ____ for the blank)
                        - "Key" - That answer of the exam

                        Input Passage:
                    """
            
            response = model.generate_content(prompt + user_input)

            response_text = response.text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]

            sd = json.loads(response_text)
            thai_text = sd["Thai translation"]          

            st.markdown('</div>', unsafe_allow_html=True)   
            st.markdown('<h3 class="response-title">คำแปลภาษาไทย:</h3>', unsafe_allow_html=True)
            st.markdown(f"<p>{thai_text}</p>", unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)   
            st.markdown('<h3 class="response-title">คำศัพท์ (Vocabulary):</h3>', unsafe_allow_html=True)
            suggestion_df = pd.DataFrame.from_dict(sd['Words'])
            st.table(suggestion_df)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<h3 class="response-title">แบบฝึกหัดเติมคำ (Fill-in the blank):</h3>', unsafe_allow_html=True)
            exams = sd['Exams']
            exam_num = 1
            for exam in exams:
                st.write(f"{exam_num}. " + exam['Exam'])
                exam_num += 1
            
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)



            st.markdown('<h3 class="response-title">เฉลย (Key):</h3>', unsafe_allow_html=True)
            exams = sd['Exams']
            exam_num = 1
            for exam in exams:
                st.write(f"{exam_num}. " + exam['Key'])
                exam_num += 1
            
            st.markdown('</div>', unsafe_allow_html=True)

            csv_content = suggestion_df.to_csv(index=False)
            st.download_button(
                label="ดาวน์โหลดไฟล์คำศัพท์ (CSV)",
                data=csv_content,
                file_name="chinese_vocab_data.csv",
                mime="text/csv"
            )

        except Exception as e:
            st.error(f"เกิดข้อผิดพลาด: {e}")