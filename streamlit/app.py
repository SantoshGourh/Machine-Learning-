import streamlit as st
import pandas as pd 
import numpy as np

#Title of the the application 
st.title("Hello Streamlit")

##DisplAy a simple text 
st.write("This is a simple text")

##Create a simple dataframe
df = pd.DataFrame({
    'first column' :  [1,2,3,4],
    'second column' : [10,20,30,40]
    })

##Display the data frame 

st.write("Here is the dataframe")
st.write(df)

##Create a line chart
chart_data  = pd.DataFrame(
    np.random.randn(20,3),columns=['a','b','c']
)

st.line_chart(chart_data)