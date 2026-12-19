import streamlit as st 
import pandas as pd

st.title("Streamlit text Input")

name = st.text_input("Enter your name:")
if name:
    st.write(f"Hello {name}")
    
    
age = st.slider(
    "Select Your Age",
    min_value=0,
    max_value=100,
    value=25
)
st.write(f"Your age is: {age}")

options = ["Java", "CPP" ,"Python","Javascript"]

choice = st.selectbox("Choose your favourite language",options)
st.write(f"Your selected choice: {choice}")
    
    
df = pd.DataFrame({
    "Name" : ["John","Jane","Jake","Jill"],
    "Age" : [28,24,35,40],
    "City" : ["NY" , "LA","Chicago","Houston"]
})    

df.to_csv("SampleData.csv")

st.write(df)

uploaded_file = st.file_uploader("Choose a csv file",type="csv")

if uploaded_file is not None:
    df1 = pd.read_csv(uploaded_file)
    st.write(df1)