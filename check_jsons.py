import ast

lines = []
with open("synthetic_data2.json", 'r') as infile:
    for line in infile.readlines():
        lines.append(ast.literal_eval(line))


for dictionary in lines:
    assert len(dictionary['words']) == len(dictionary['events'])
    print(len(dictionary['words']), len(dictionary['events']))
    for w, l in zip(dictionary['words'], dictionary['events']):
        print(w, l)