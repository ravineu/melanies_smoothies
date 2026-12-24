# Import python packages
import streamlit as st
from snowflake.snowpark.functions import col
#this import is added for api
import requests  

#this isto add pandas
import pandas as pd

# Write directly to the app
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")
st.write( "Choose the fruits you want in your custom Smoothie!"
)

name_on_order = st.text_input('Name on Smoothi:')
st.write('The name on your Smoothie will be:', name_on_order)

cnx = st.connection("snowflake")
session =cnx.session()
#session = get_active_session()
#my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'))
my_dataframe = session.sql("""
    SELECT FRUIT_NAME, SEARCH_ON
    FROM SMOOTHIES.PUBLIC.FRUIT_OPTIONS
""")

# Convert Snowpark DataFrame to Pandas DataFrame
pd_df = my_dataframe.to_pandas()

# Display Pandas DataFrame
st.dataframe(pd_df, use_container_width=True)
# Temporarily stop execution
#st.stop()

ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    pd_df['FRUIT_NAME'].tolist(),
    max_selections=5
)

if ingredients_list:

    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string +=fruit_chosen +' '
        
        # Retrieve SEARCH_ON value from Pandas DataFrame
        search_on=pd_df.loc[
                            pd_df['FRUIT_NAME'] == fruit_chosen, 
                            'SEARCH_ON'
        ].iloc[0]

        
        #st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        
        st.subheader(fruit_chosen + ' Nutrition Information')

        # Call API using SEARCH_ON instead of FRUIT_NAME
        smoothiefroot_response = requests.get(f"https://my.smoothiefroot.com/api/fruit/{search_on}")
        #st.text(smoothiefroot_response.json())
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width = True)
     

    #st.write(ingredients_string)

    my_insert_stmt = """ insert into smoothies.public.orders(ingredients, name_on_order)
                    values ('""" + ingredients_string + """','""" +name_on_order+"""')"""

    #st.write(my_insert_stmt)
    #st.stop()
    
    time_to_insert = st.button('Submit Order')
    
    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success(f'Your Smoothie is ordered, {name_on_order}!', icon="✅")



    

