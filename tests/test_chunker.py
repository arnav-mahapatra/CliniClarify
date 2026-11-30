import pytest
from transformers import AutoTokenizer

from services.ingestion import DocumentRecord

@pytest.fixture(scope='session')

def tokenizer():
    return AutoTokenizer.from_pretrained('sentence-transformers/all-MiniLM-L6-v2',use_fast=True)

@pytest.fixture

def sample_document():
    
    text='''
Chronic Obstructive Pulmonary Disease (COPD)

Overview

Chronic Obstructive Pulmonary Disease (COPD) is a long-term lung condition that makes breathing difficult. It is commonly associated with restricted airflow and persistent respiratory symptoms.

The condition usually develops over several years. Early diagnosis and appropriate treatment can help patients manage symptoms and improve their quality of life.

Causes

Smoking is one of the most common causes of COPD. Long-term exposure to cigarette smoke can damage the airways and the air sacs inside the lungs.

Air pollution, occupational dust, and chemical fumes can also contribute to the development of COPD. In some cases, genetic factors may increase a person's risk.

Symptoms

Common symptoms include persistent coughing, wheezing, chest tightness, and shortness of breath. These symptoms may become more noticeable during physical activity.

Some patients may also experience excessive mucus production and frequent respiratory infections. Symptoms generally become more severe as the disease progresses.

Diagnosis

Doctors commonly use spirometry to measure how much air a patient can inhale and exhale. This test also measures how quickly air can be expelled from the lungs.

Additional investigations may include chest X-rays, CT scans, and blood tests. These tests help doctors evaluate lung function and rule out other possible conditions.

Treatment

COPD treatment focuses on controlling symptoms and preventing further damage to the lungs. Treatment plans depend on the severity of the disease and the patient's overall health.

Bronchodilators are commonly prescribed to relax the muscles surrounding the airways. Inhaled corticosteroids may also be recommended for certain patients to reduce airway inflammation.

Pulmonary rehabilitation can help patients improve their exercise capacity and breathing techniques. Patients are also encouraged to stop smoking and avoid exposure to respiratory irritants.

Prevention

Avoiding cigarette smoke is one of the most effective ways to reduce the risk of COPD. People should also limit exposure to dust, fumes, and indoor air pollution.

Regular physical activity and a healthy lifestyle can support overall respiratory health. Individuals working in environments with harmful particles should use appropriate protective equipment.

When to Contact a Medical Professional

Patients should consult a doctor if they experience persistent coughing, worsening breathlessness, or frequent respiratory infections.

Severe difficulty breathing, bluish lips, or sudden confusion may indicate a medical emergency. Immediate medical attention should be sought in such situations.

Summary

COPD is a chronic respiratory condition that requires long-term management. Early diagnosis, appropriate medication, lifestyle changes, and regular medical follow-ups can help patients manage the disease effectively.

    
    '''
    

# @pytest.mark.parametrize("chunk_size", [0, -1, -10])


def test_token_counts():