from services.expander import (
    load_acronyms_dict,
    detect_candidate_terms,
    expand_note,
    AcronymEntry,
    ExpansionResult,
)

test_dictionary = {
    "COPD": AcronymEntry(
        abbreviation="COPD",
        expansion="Chronic Obstructive Pulmonary Disease",
        notes="One of our 6 target conditions",
        is_ambiguous=False,
        is_caution=False
    ),

    "OR": AcronymEntry(
        abbreviation="OR",
        expansion="Operating Room",
        notes="CAUTION - the plain English word 'or' can false-match this pattern (e.g. 'shrimp OR seafood allergy' is NOT an abbreviation). Lookup code should ideally check surrounding context or require different capitalization rules.",
        is_ambiguous=False,
        is_caution=True
    ),

    "PA": AcronymEntry(
        abbreviation="PA",
        expansion="Pulmonary Artery OR Posteroanterior (X-ray view)",
        notes="GENUINELY AMBIGUOUS - confirmed both meanings occur in this dataset (e.g. 'PA systolic pressure' = Pulmonary Artery; 'chest x-ray PA and lateral' = Posteroanterior). 'Physician Assistant' does NOT appear - original entry was wrong. Needs surrounding-word rule: PA near 'pressure/valve/hypertension' = Pulmonary Artery; PA near 'x-ray/lateral/film' = Posteroanterior",
        is_ambiguous=True,
        is_caution=False
    )
}

def test_unambiguous_expansion():

  text= "A patient is having COPD"
  obj= expand_note(text,test_dictionary)
  assert obj.expanded_text == "A patient is having COPD (Chronic Obstructive Pulmonary Disease)"
  assert obj.expanded_count==1
  
def test_idempotency():

  text= "A patient is having COPD (Chronic Obstructive Pulmonary Disease)"

  obj= expand_note(text,test_dictionary)

  assert obj.expanded_text == "A patient is having COPD (Chronic Obstructive Pulmonary Disease)"
  assert obj.expanded_count ==0 


def test_caution_term():
  text= "A person was taken to OR"

  obj= expand_note(text,test_dictionary)

  assert obj.expanded_text== "A person was taken to OR"
  assert obj.expanded_count==0 


def test_ambiguous_term():

  text= "PA is disfigured."
  obj= expand_note(text, test_dictionary) 
  assert obj.expanded_text ==  "PA is disfigured."
  assert "PA" in obj.ambiguous_terms

def test_unknown_term():

  text= "XYZ was found in your body."
  obj = expand_note(text,test_dictionary) 
  assert obj.expanded_text == "XYZ was found in your body."

  assert "XYZ" in obj.unknown_terms