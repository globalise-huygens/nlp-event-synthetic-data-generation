"""
This code was written by Claude
I checked if it worked correctly by running check_jsons.py
"""

import csv
import json
import re
import sys

# Tokenizer: words (letters/digits/underscore incl. accented chars) or single punctuation chars
TOKEN_RE = re.compile(r"[A-Za-zÀ-ÿ0-9']+|[^\sA-Za-zÀ-ÿ0-9']", re.UNICODE)

# Matches one bracketed span, e.g. [vervoerd]
BRACKET_RE = re.compile(r"\[([^\]]+)\]")


def tokenize(text):
    return TOKEN_RE.findall(text)


def process_sentence(sentence, event_label):
    """
    Splits the sentence on bracketed spans, tokenizes each piece,
    and tags tokens that came from inside brackets with event_label.
    Everything else is tagged 'O'.
    """
    words = []
    events = []

    pos = 0
    for m in BRACKET_RE.finditer(sentence):
        # text before this bracket -> O
        before = sentence[pos:m.start()]
        for tok in tokenize(before):
            words.append(tok)
            events.append("O")

        # bracketed content -> event_label for every token inside
        inside = m.group(1)
        inside_toks = tokenize(inside)
        for tok in inside_toks:
            words.append(tok)
            events.append(event_label)

        pos = m.end()

    # remainder after the last bracket
    remainder = sentence[pos:]
    for tok in tokenize(remainder):
        words.append(tok)
        events.append("O")

    return words, events


def main(in_path, out_path):
    with open(in_path, newline="", encoding="utf-8") as f_in, \
         open(out_path, "w", encoding="utf-8") as f_out:
        reader = csv.DictReader(f_in)
        for row in reader:
            sentence = row["generated_sentence"]
            event_label = row["event"].strip()
            words, events = process_sentence(sentence, event_label)
            f_out.write(json.dumps({"words": words, "events": events}, ensure_ascii=False) + "\n")


main('final_synthetic.csv', 'synthetic_data3.json')

#if __name__ == "__main__":
    #in_path = sys.argv[1] if len(sys.argv) > 1 else "input.csv"
    #out_path = sys.argv[2] if len(sys.argv) > 2 else "output.jsonl"
    #main(in_path, out_path)


