"""
The basis of this code was provided to me by Kay Pepping

outputs a csv with synthetic sentences in the style of the VOC archives, also annotated synthetically

Needs an openai API key (in your environment settings)
"""

import os
from openai import OpenAI
import pandas as pd
import rdflib
import csv


def set_up_graph(filename):
    """
    Takes the name of a file containing Turtle RDF and returns a graph.

    Parameters:
    filename (str): The path to the Turtle (.ttl) file.

    Returns:
    rdflib.Graph: An RDFLib Graph populated with data from the Turtle file.
    """
    g = rdflib.Graph()
    g.parse(filename, format="turtle")
    return g

def set_up_name_csv(filename):
    df = pd.read_csv(filename)
    data = [{"name": str(row['Appellation']), "function": str(row['Beroep']), "year": str(row['AnnotationDate']), "location": str(row['Location'])} for row in df.to_dict('records')]
    return(data)

def make_output(row, template, example, eventtype): #added eventtype argument
    gen_sen = use_class(row['label'], row['definition'], template, example)
    output = [[gen_sen, eventtype]]
    return pd.DataFrame(output, columns=['generated_sentence', 'event'])

def make_output_names(row, template, example, eventtype): #added eventtype argument
    gen_sen = use_name_class(row['name'], row['function'], row['location'], template, example)
    output = [[gen_sen, eventtype]]
    print(output)
    return pd.DataFrame(output, columns=['generated_sentence', 'event'])


# ttl = 'pp_scheme_goederen.ttl', dataselection = 50:80
def main(output_file, external_dataset, samplesize, template, example, eventtype): #added eventtype argument
    # set up error log file
    error_log_file = 'error_log.csv'
    # Ensure error log has a header
    if not os.path.exists(error_log_file):
        with open(error_log_file, 'w', encoding='utf-8') as f:
            f.write('uri,definition,error\n')

    if str(external_dataset).endswith('.ttl'):
        g = set_up_graph(external_dataset)

        def_query = """
        PREFIX skos:<http://www.w3.org/2004/02/skos/core#>
    
        SELECT ?uri ?label ?definition
        WHERE {
        ?uri a skos:Concept;
        skos:prefLabel ?label;
        skos:definition ?definition .
    
        FILTER (lang(?label) = "nl" && lang(?definition) = "nl")
    
        }
    
        """
        qres = g.query(def_query)
        data = [{"label": str(row.label), "definition": str(row.definition).split('\n')[0]} for row in qres]
        df = pd.DataFrame(data)

        try:
            df = df.sample(samplesize)
        except ValueError:
            df = df.sample(samplesize, replace=True)

        # write header only once
        if not os.path.exists(output_file):
            # write the header using the first row
            first_row = make_output(df.iloc[0], template, example, eventtype)
            first_row.to_csv(output_file, index=False, mode='w')
            start_index = 1
        else:
            start_index = 0

        # then go through every row
        for idx in range(start_index, len(df)):
            row = df.iloc[idx]
            result_df = make_output(row, template, example, eventtype)
            result_df.to_csv(output_file, index=False, mode='a', header=False)

    else:

        data = set_up_name_csv('external_datasets/naam_functie_plaats_jaarboek_1794.csv')
        df = pd.DataFrame(data)

        df = df.sample(samplesize)


        # write header only once
        if not os.path.exists(output_file):
            # write the header using the first row
            first_row = make_output_names(df.iloc[0], template, example, eventtype)
            first_row.to_csv(output_file, index=False, mode='w')
            start_index = 1
        else:
            start_index = 0

        # then go through every row
        for idx in range(start_index, len(df)):
            row = df.iloc[idx]
            result_df = make_output_names(row, template, example, eventtype)
            result_df.to_csv(output_file, index=False, mode='a', header=False)


def askgpt(input, max_tokens=None, logit_bias=None, model="gpt-4o"): # try gpt5.5 # used gpt-4o
    with open("OPENAI_API_KEY.env") as f:
        OPENAI_API_KEY = f.readline().strip()

    client = OpenAI(
        # API key in .env file in root directory
        api_key=OPENAI_API_KEY
    )

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": input}],
        max_tokens=max_tokens,
        temperature=1,  # from 1.5 bullshit enters, until 0.5 same exact syntax
        logit_bias=logit_bias
    )
    return response.choices[0].message.content


def make_template_and_example_dict():
    # open the template and the example data seperately and read as lists of dictionaries
    with open('prompt_material/annotation_examples.csv', 'r') as infile:
        reader = csv.DictReader(infile)
        example_dicts = [row for row in reader]

    with open('prompt_material/prompt_templates.csv', 'r') as infile:
        reader = csv.DictReader(infile)
        prompt_dicts = [row for row in reader]

    # create a new list of dictionaries in which we match prompts to fitting examples

    combis = []
    for template in prompt_dicts:
        if template['example'] == 'Yes':  # check if this template needs an example
            if template['dataset'] != 'None':  # check if this template works with an external dataset
                for example in example_dicts:
                    possible_combination = {}
                    if example['event'] == template['event'] and example['dataset'] == template['dataset']:
                        possible_combination['template'] = template['prompt']
                        possible_combination['example'] = example['example']
                        possible_combination['dataset'] = template['dataset']
                        possible_combination['event'] = template['event'] #added
                        combis.append(possible_combination)
            else:  # if not working with an external dataset
                for example in example_dicts:
                    possible_combination = {}
                    if example['event'] == template['event']:
                        possible_combination['template'] = template['prompt']
                        possible_combination['example'] = example['example']
                        possible_combination['dataset'] = 'None'
                        possible_combination['event'] = template['event'] # added
                        combis.append(possible_combination)
        else:  # if prompt does not need an example
            possible_combination = {}
            possible_combination['template'] = template['prompt']
            possible_combination['example'] = 'None'
            possible_combination['dataset'] = template['dataset']
            possible_combination['event'] = template['event'] # added
            combis.append(possible_combination)

    return (combis)

class SentenceGeneratorName:
    def __init__(self, name, function, location, template, example):
        self.name = name
        self.function = function
        self.location = location
        self.template = template
        self.example = example

    def createSentence(self):
        info = {"example": self.example, "name": self.name, "function": self.function, "location": self.location}

        prompt = self.template.format(**info)
        generated_sentence = askgpt(prompt)

        return generated_sentence  # .strip('"')

class SentenceGenerator:
    def __init__(self, label, definition, template, example):
        self.label = label
        self.definition = definition
        self.template = template
        self.example = example

    def createSentence(self):
        info = {"example": self.example, "label": self.label, "definition": self.definition}

        prompt = self.template.format(**info)
        generated_sentence = askgpt(prompt)

        return generated_sentence  # .strip('"')


def use_class(label, definition, template, example):
    x = SentenceGenerator(label, definition, template, example)
    return x.createSentence()

def use_name_class(name, function, location, template, example):
    x = SentenceGeneratorName(name, function, location, template, example)
    return x.createSentence()


if __name__ == '__main__':

    # read template csv
    template_list = make_template_and_example_dict()
    for dict in template_list:

        #if '{name}' in dict['template']:
            #main('final_synthetic.csv', 'external_datasets/' + dict['dataset'], 15, dict['template'], dict['example'], dict['event'])
        main('final_synthetic.csv', 'external_datasets/' + dict['dataset'], 15, dict['template'], dict['example'], dict['event'])



### for final_synthetic: I ran everything with sample size 15 except for the templates with name which I ran with sample size 30

