# Project 1 Healthcare Insurance Cost Analysis

- **GitHub repository:** jaytsw/healthcare-insurance-analysis
- **Deployed Streamlit dashboard:** to be added

## Purpose

A junior data analyst project for the planning team of a fictional
healthcare insurance organisation. It prepares the Kaggle Healthcare
Insurance dataset and explores how recorded medical insurance charges vary
with smoking status, age, BMI and region. Findings describe associations in
this dataset, not causes.

## Business questions

1. How do recorded charges differ between smokers and non-smokers?
2. What relationships are visible between age, BMI and recorded charges?
3. How do mean and median charges compare across regions, including when
   smokers and non-smokers are considered separately?

## Folder structure

```
healthcare-insurance-analysis/
├── app.py                         Streamlit dashboard
├── requirements.txt               Python packages and versions
├── README.md                      This file
├── data/
│   ├── raw/insurance.csv          Original Kaggle file (never edited)
│   └── cleaned/                   Created by the notebook
│       ├── insurance_cleaned.csv
│       ├── data_dictionary.csv
│       └── change_log.csv
└── notebooks/
    └── healthcare_insurance_analysis.ipynb
```

## Setup and running

Requires Python 3.10 or later.

```
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
```

1. Download insurance.csv from the dataset page and save it in
   data/raw/.
2. Open the notebook in VS Code or with jupyter notebook, restart the
   kernel and choose Run All. This creates the cleaned files in
   data/cleaned/.
3. Start the dashboard from the project folder with streamlit run app.py.

## Deployment (Streamlit Community Cloud)

1. Push the project to GitHub, including app.py, requirements.txt and
   data/cleaned/insurance_cleaned.csv.
2. At share.streamlit.io choose 'Create app', select the repository, the
   main branch and app.py, then 'Deploy'.
3. Open the deployed link, test the filters and add the link above.

## Dataset source and permissions

- Healthcare Insurance dataset, Kaggle (user willianoliveiragibin):
  https://www.kaggle.com/datasets/willianoliveiragibin/healthcare-insurance
- Secondary data, downloaded as insurance.csv on 06/11/26.
- Licence: https://creativecommons.org/publicdomain/zero/1.0/.

## AI acknowledgement

ChatGPT & CoPilot