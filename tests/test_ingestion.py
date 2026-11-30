import pytest 

from services.ingestion import(
    discover_files,
    compute_content_hash,
    load_document,
    load_corpus
)

def test_discover_files(tmp_path):
    
    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    
    file1= kb/'Conditions'/'COPD.txt'
    file2 = kb/'Medications'/'Aspirin.txt'
    
    file1.write_text('copd contents...')
    file2.write_text('about aspirin...')
    
    assert len(discover_files(tmp_path))==2



def test_txt_files(tmp_path):
    
    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    file1= kb/'Conditions'/'COPD.txt'
    file2 = kb/'Medications'/'Aspirin.txt'
    file3=kb/'Conditions'/'AID.csv'
    file4=kb/'Medications'/'para.pdf'
    
    file1.write_text('somethingsomething')
    file2.write_text('aspirin works!')
    file3.write_text('aidddd')
    file4.write_text('paraa')
    
    assert len(discover_files(tmp_path))==2


def test_deterministic_ordering(tmp_path):
        
    
    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    
    file1= kb/'Conditions'/'COPD.txt'
    file2 = kb/'Medications'/'Aspirin.txt'
    
    file1.write_text('copd contents...')
    file2.write_text('about aspirin...')

    records=load_corpus(tmp_path)
    
    assert records[1].title== 'Aspirin' and records[0].title=='COPD'  #sorted first according to the category names!
    
    
        
        

    

def test_metadata(tmp_path):
     
    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    
    file1= kb/'Conditions'/'COPD.txt'
    
    file1.write_text('copd contents...')
    
    
    record=load_document(file1,tmp_path)
    
    assert record.title== 'COPD'
    assert record.document_id=='Conditions/COPD'
    assert record.source_path=='Conditions/COPD.txt'
    assert record.category== 'Conditions'
    
def test_empty_doc(tmp_path):

    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    
    file1= kb/'Conditions'/'COPD.txt'
    
    file1.write_text('')
    
    with pytest.raises(ValueError):
        load_document(file1,tmp_path)
        
def test_identical_content_hash():
    
    text= "It is a chronic disease."
    
    hash1= compute_content_hash(text)
    hash2 = compute_content_hash(text)
    
    assert hash1==hash2

def test_different_content_hash():
    text= "It is a chronic disease."
    text2 = "It is a chronic disease but supressable overtime"
    
    hash1= compute_content_hash(text)
    hash2 = compute_content_hash(text2)
    
    assert hash1!=hash2


def test_duplicate_file_processing(tmp_path):
    
    kb = tmp_path/'data'/'knowledge_base'
    
    (kb/'Conditions').mkdir(parents=True)
    (kb/'Medications').mkdir()
    
    file1= kb/'Conditions'/'COPD.txt'
    file2 = kb/'Medications'/'Aspirin.txt'
    
    file1.write_text('copd contents...')    # see how the file types and their titles are different still one rejected due to same content
    file2.write_text('copd contents...')   
    
    
    assert len(load_corpus(tmp_path))==1


def test_missing_directory(tmp_path):
    
    with pytest.raises(FileNotFoundError):
        discover_files(tmp_path)    