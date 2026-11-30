from services.ingestion import DocumentRecord
from dataclasses import dataclass
from transformers import AutoTokenizer,PreTrainedTokenizerBase
import re
from collections.abc import Iterator


@dataclass

class ChunkRecord:
    chunk_id : str
    document_id : str
    title : str
    category : str
    source_path : str
    section : str|None
    text : str
    start_offset: int
    end_offset: int
    


def count_tokens(text: str, tokenizer: PreTrainedTokenizerBase)->int :
    
    encode=tokenizer(text,add_special_tokens=False, truncation=False,return_offsets_mapping= True)
    return len(encode['input_ids'])
    
def split_token_windows(text: str, tokenizer: PreTrainedTokenizerBase,chunk_size: int, overlap:int,base_offset:int=0)-> list[tuple[int,int]]:
    
    if chunk_size<=0:
        raise ValueError('chunk size should be greater than 0')
    if overlap<0 or overlap>=chunk_size:
        raise ValueError('overlap must be greater than 0 and less than the chunk_size')
    
    encoding  = tokenizer(text,
                          add_special_tokens=False,
                          truncation=False,
                          return_offsets_mapping=True)
    

    
    total_tokens= len(encoding['input_ids'])

    if total_tokens==0:
        return []
    
    offsets = encoding['offset_mapping']
    windows=[]   
    i=0
    
    while(True):
        j=min(total_tokens,i+chunk_size)  # only in the last chunk j will be set to the total_tokens
        
        start_offset = base_offset + offsets[i][0]
        end_offset = base_offset + offsets[j-1][1]
        
        windows.append((start_offset,end_offset))
        
        
        if j==total_tokens:
            break
        i=j-overlap


    return windows          
     
def detect_sections_helper(text:str,pattern:str)-> list[tuple[str|None,int]]:
    
    
    
    matches = re.finditer(pattern,text,flags=re.MULTILINE)
    info= []
    
    for m in matches:
        info.append((m.group(),m.start()))
        
    return info
    
    
def detect_sections(text:str)-> list[tuple[str|None,int,int]]:
    
    # TYPE1: finding the questions related headings. 
    
    
    pattern1= r"^(?:What|Why|How|Who|Can)\b[^\n]*\?$"
    
    info = detect_sections_helper(text,pattern1)
    
            
    # TYPE2: fixed list headings
    
    headings = {
        "Causes",
        "Home Care",
        "Side Effects",
        "Dosage & Administration",
        "Precautions & Warnings",
        "Indications / Uses:",
        "Considerations",
        "When to Contact a Medical Professional",
        "Summary",
        "Drug Class & Mechanism:",
        "Missed Dose Guidelines",
        "Storage & Disposal",
        "Emergency / Overdose",
        "Special Dietary Instructions",
        "Other uses for this medicine",
        "In case of emergency/overdose"
    }
    

    for heading in headings:
        
        pattern2 = r"^[ \t]*" + re.escape(heading) + r"[ \t]*$"
        
        info= info+detect_sections_helper(text,pattern2)
     
    # TYPE 3: The ones ending with 'overview' word 
    
        
    pattern3 = r'^[ \t]*[^\n]*Overview[ \t]*$'   
    
    info = info+ detect_sections_helper(text,pattern3)
    
    
    if not info:
        info.append((None, 0))
    
    
    info = sorted(info,key= lambda x: x[1])
    
    if info[0][1]!=0:
        info.append((None,0))
    
    info= sorted(info,key=lambda x:x[1])
    
    sections = []
    
    i=0
    
    while True:
        
        if i== len(info)-1:
            sections.append((info[i][0],info[i][1],len(text)))
            break
        
        sections.append((info[i][0],info[i][1],info[i+1][1]))
        
        i+=1

    
    return sections        
        
#####   ##################################################


def extract_paragraphs(text:str, base_offset:int)-> list[tuple[int,int]]:
    
    paras=[]
    units = re.finditer(r"\S(?:.*?\S)?(?=\n\s*\n|\Z)",text,flags=re.MULTILINE|re.DOTALL)
    
    for unit in units:
        start_offset= unit.start()+base_offset
        end_offset=unit.end()+base_offset
        
        paras.append((start_offset,end_offset))
    
    return paras    
        
def extract_sentences(text:str,base_offset:int)-> list[tuple[int,int]]:
    
    sentences=[]
    units = re.finditer(r".+?(?:[.!?]+(?=\s|$)|$)",text,flags=re.MULTILINE|re.DOTALL)
    
    for unit in units:
        start_offset= unit.start()+base_offset
        end_offset=unit.end()+base_offset
        
        sentences.append((start_offset,end_offset))

    return sentences      

def merge_units(text:str, tokenizer:PreTrainedTokenizerBase, units:list[tuple[int,int]],
                chunk_size:int,base_offset:int)-> list[tuple[int,int]]:
    chunks=[]
    current= None
    
    for unit in units:
        if current is None:
            current=unit
            continue
        
        start = current[0]
        end= unit[1]
        
        candidate= text[start-base_offset:end-base_offset]
        
        if count_tokens(candidate,tokenizer)<=chunk_size:
            current= (start,end)
        else:
            chunks.append(current)
            current=unit 
    
    if current is not None:
        chunks.append(current)
     
    
    return chunks                

def recursive_split(text:str,tokenizer:PreTrainedTokenizerBase,chunk_size:int,overlap:int,
                    base_offset:int=0)-> list[tuple[int,int]]:
    
    if chunk_size<=0:
        raise ValueError('chunk size should be greater than 0')
    if overlap<0 or overlap>=chunk_size:
        raise ValueError('overlap must be greater than 0 and less than the chunk_size')
    
    
    
    if count_tokens(text,tokenizer)<=chunk_size:
        return [(base_offset,base_offset+len(text))]
    
    paras= extract_paragraphs(text,base_offset)
    processed_units=[]
    
    for start,end in paras:
        
        para= text[start-base_offset:end-base_offset]
        
        if count_tokens(para,tokenizer)<=chunk_size:
            processed_units.append((start,end))
        else:
            
            sentences = extract_sentences(para,start)
            
            for s,e in sentences:
                
                sentence= text[s-base_offset:e-base_offset]
                
                if count_tokens(sentence,tokenizer)<=chunk_size:
                    processed_units.append((s,e))
                else:
                    
                    windows = split_token_windows(sentence,tokenizer,
                                                  chunk_size,overlap,
                                                  s)        
                    processed_units.extend(windows)
    
    return merge_units(text,tokenizer,processed_units,chunk_size,base_offset)                



##################################################




def fixed_size_chunking(document: DocumentRecord,tokenizer: PreTrainedTokenizerBase,chunk_size:int=220,overlap:int=30)-> list[ChunkRecord]:
    
    chunk_splits=  split_token_windows(document.text,tokenizer,chunk_size,overlap)           
    result=[]
    for index, (start_offset,end_offset) in enumerate(chunk_splits):
        chunk_id = f'{document.document_id}::fixed::{index:03d}'
        content= document.text[start_offset:end_offset]
        
        result.append(ChunkRecord(chunk_id,document.document_id,document.title,document.category,document.source_path,
                                  None,content,start_offset,end_offset))
    
    return result


def section_aware_chunking(document:DocumentRecord,tokenizer:PreTrainedTokenizerBase,
                            chunk_size:int,
                            overlap:int,
                            )-> list[ChunkRecord]:
    
    chunk_r=[]
    sections= detect_sections(document.text)
    
    for section in sections:
        
        chunks=recursive_split(document.text[section[1]:section[2]],tokenizer,
                               chunk_size,
                               overlap,section[1])
        
        for start,end in chunks:
            chunk_r.append(ChunkRecord(f'{document.document_id}::section::{len(chunk_r):03d}',
                                       document.document_id,
                                       document.title,
                                       document.category,
                                       document.source_path,
                                       section[0],
                                       document.text[start:end],
                                       start,end))
            
        
    return chunk_r


def chunk_corpus(documents:list[DocumentRecord],tokenizer:PreTrainedTokenizerBase,
                 chunk_size:int=220,strategy:str='section',overlap:int=30)-> list[ChunkRecord]:
    
    if strategy== 'whole':
        
        chunk_r=[]
        
        for doc in documents:
            chunk_r.append(ChunkRecord(f'{doc.document_id}::whole::000',
                                       doc.document_id,
                                       doc.title,
                                       doc.category,
                                       doc.source_path,
                                       None,
                                       doc.text,
                                       0,len(doc.text)
                                       ))    
         
        return chunk_r   
    
    if strategy=='fixed':
        chunk_r=[]
        
        for doc in documents:
            chunk_r+=fixed_size_chunking(doc,tokenizer,chunk_size,overlap)
        
        return chunk_r
    
    
    if strategy=='section':
        

        chunk_r=[]
        
        for doc in documents:
            chunk_r+=section_aware_chunking(doc,tokenizer,chunk_size,overlap)
        
        return chunk_r    
    
    raise ValueError('unknown chunking strategy')