# Code to generate synthetic data for extracting the events _Translocaiton_ and _Transportation_ from the VOC archive

## intended usage
This code is made to create synthetic language data in the style of the VOC archives. It should not be used for general event extraction.

Run _generate.py_ to create synthetic data. It can be run several times to create as much synthetic data as desired.

The code uses external datasets to infuse knowledge on domain-specific entities. These datasets are not included here but should be added and put in a folder named _external_datasets_. Two of the external datasets we used are available on Dataverse: https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/MD59SC and https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/5PZPPK

## publication

This code is used in the paper "ROBE: Reversed-Order-Biased-Experts for Extracting Extreme Long-tail Events from Historical Texts" by Stella Verkijk and Piek Vossen (2026), available here: https://ceur-ws.org/Vol-4340/paper21.pdf
