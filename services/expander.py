from dataclasses import dataclass
import re
import pandas as pd

@dataclass

class AcronymEntry:
  abbreviation: str
  expansion: str
  notes: str
  is_ambiguous: bool
  is_caution: bool 
  

@dataclass

class ExpansionResult:
  original_text: str
  expanded_text: str
  expansions_applied: list[dict]
  expanded_count:int
  ambiguous_terms: list[str]
  unknown_terms: list[str]


def load_acronyms_dict(csv_path: str)-> dict[str,AcronymEntry]:
  dataset= pd.read_csv(csv_path).fillna('')
  dataset_dict = {}
  for i in range(len(dataset)):
    row= dataset.iloc[i]

    notes = row['notes']

    value = AcronymEntry(row["abbreviation"],row["expansion"],notes, True if "AMBIGUOUS" in notes.upper() else False, True if "CAUTION" in notes.upper() else False)
    dataset_dict[row["abbreviation"]]= value

  return dataset_dict  

def detect_candidate_terms(text:str)-> list[str]:

  return list(word for word in re.findall(r"\b[A-Z]{2,6}\b",text))


def expand_note(text:str, dictionary: dict[str:AcronymEntry])-> ExpansionResult:
  
  original_text = text

  count=0
  ambiguous_terms=set()
  expansions_applied=[]
  unknown_terms= set()

  stop_words= ["AND", "OR", "THE", "FOR", "WITH", "IN", "ON", "AT", "TO", "OF", "IS", "AS", "BY"]
  roman_numerals=["II", "III", "IV", "VI", "XII"]

  abrv= detect_candidate_terms(text)

  for item in abrv:

    if item in dictionary:
      entry = dictionary[item]

      if entry.is_ambiguous or entry.is_caution:
        ambiguous_terms.add(item)
        
      else: 

        
        expanded= entry.expansion 
        store= {}

        pattern= rf'\b{item}\b\s*\({expanded}\)'
      
        if re.search(pattern,text,flags= re.IGNORECASE):  #if a term is expanded already it won't be expanded again. 
          continue
      
        text=re.sub(rf'\b{item}\b',f'{item} ({expanded})',text,count=1) #only the first time encountering the abbreviation-> it will be expanded. 
        store["term"]= item
        store["expansion"]=expanded
        
        expansions_applied.append(store)
        count+=1

    else:
      if item in stop_words or item in roman_numerals:  # if terms like OR exist in our original acronyms dictionary, then we will not term them as unknown. 
        continue
      
      unknown_terms.add(item)



  return ExpansionResult(original_text,text,expansions_applied,count,sorted(ambiguous_terms),sorted(unknown_terms))
  #note: using sorted() automatically converts set to sorted list
