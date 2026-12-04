import requests
import pandas as pd
from io import BytesIO
from google.cloud import bigquery
import json

def connect_to_Helpy(url, headers):

    print("Connecting to Helpi API...")
    
    response = requests.get(url, headers=headers)

    
    print("Status code:", response.status_code)
    print("Response length:", len(response.text))
    print("Response preview:", response.text[:500])
    
    response.raise_for_status()
    
    if not response.text.strip():
        raise ValueError("API returned an empty response")
        
    df = pd.read_csv(
        BytesIO(response.content),
        sep=";",
        encoding="utf-8-sig"
    )

    return df


def work_data(dfA):

    # Створюємо стовбець dfA['DataSource']
    dfA['DataSource'] = dfA['DataSource'] = 'Дані з Helpi'

    # Видаляємо стовбці 
    delete = ['Count', 'Id', 'BeneficiaryId', 'ServiceId']
    dfA = dfA.drop(columns=delete)

    columns = {'DataSource': 'DataSource', 
               'Дата': 'Дата', 
               'CardName': 'CardName', 
               'RoleName': 'RoleName', 
               'Виконавець': 'Виконавець', 
               'Програма': 'Програма', 
               'Напрямок': 'Напрямок', 
               'Проєкт': 'Проєкт',  
               'Кількість бенефіціарів': 'Кількість бенефіціарів', 
               'Прізвище': 'Прізвище', 
               "Ім'я": "Ім'я", 
               'По батькові': 'По батькові',  
               'Дата народження': 'Дата народження', 
               'Стать': 'Стать', 
               'Телефон': 'Телефон',  
               'Інвалідність': 'Інвалідність', 
               'Чи належить людина до ромської національної меншини': 'Чи належить людина до ромської національної меншини', 
               'Назва заходу': 'Назва заходу', 
               'Структура навчальної програми': 'Структура навчальної програми', 
               'Офіс': 'Офіс', 
               'Формат проведення': 'Формат проведення', 
               'Місце надання послуги (область)': 'Місце надання послуги Область',
               'Місце надання послуги (область) (код)': 'Місце надання послуги Область код',
               'Місце поточного проживання (область)': 'Місце поточного проживання Область',
               'Місце поточного проживання (область) (код)': 'Місце поточного проживання Область код'
    }
    
    dfA = dfA.rename(columns=columns)[columns.values()]
        
    return dfA


def correct_data_type(dfA):

    dfA = dfA.astype('string')
    dfA['Дата'] = pd.to_datetime(dfA['Дата']).dt.date

    return dfA

# Тут має щось буть ...



# key = r"D:\data_science\R2P_service_acount_API_key.json"
project = "forward-bucksaw-515009-h0"
dataset = "all_datasets"
table = "Helpi_data"
write_mode="WRITE_TRUNCATE"


def upload_to_bigquery(df, key_json, project, dataset, table, write_mode):

    # 1. Connect to BigQuery
    client = bigquery.Client.from_service_account_info(json.loads(key_json),project=project)
    
    # 2. Define table
    table_id = f"{project}.{dataset}.{table}"

    # 3. Configure upload
    job_config = bigquery.LoadJobConfig(write_disposition=write_mode)

    # 4. Upload DataFrame
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)

    # 5. Wait for completion
    job.result()

    # 6. Get table information
    result = client.get_table(table_id)


    return result





def run_helpi(url, headers, key_json):
    
    df = connect_to_Helpy(url, headers)
    df = work_data(df)
    df = correct_data_type(df)
    upload_to_bigquery(df, key_json, project, dataset, table, write_mode)


