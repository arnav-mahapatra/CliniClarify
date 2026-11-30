from dataclasses import dataclass
from pathlib import Path
import hashlib 

@dataclass 

class DocumentRecord:
    document_id: str
    title: str
    category: str
    source_path: str
    text: str
    content_hash: str


def discover_files(root_dir:Path)-> list[Path]:
    
    target= root_dir/'data'/'knowledge_base'
    if not target.is_dir():
        
        raise FileNotFoundError('The knowledge base does not exist')
        
    file_paths= sorted(path for path in target.rglob('*.txt') if path.is_file()   )
    
    if not file_paths:
        raise ValueError('No .txt file exists')
    
    return file_paths 

def compute_content_hash(text: str)-> str:
    
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def load_document(file_path: Path, root_dir: Path)-> DocumentRecord:
    
    content= file_path.read_text(encoding='utf-8')
    
    if not content.strip():
        raise ValueError('no content found in the file')
    
    content=content.strip() #normalizing
    title= file_path.stem
    category= file_path.parent.name
    
    relative_path = file_path.relative_to(root_dir/'data'/'knowledge_base')
    
    doc_id = relative_path.with_suffix('').as_posix()
    source_path= relative_path.as_posix()
    content_hash = compute_content_hash(content)
    
    
    return DocumentRecord(doc_id,title,category,source_path,content,content_hash)

def load_corpus(root_dir:Path)-> list[DocumentRecord]:
    
    
    file_paths = discover_files(root_dir)
    corpus = []
    
    for fp in file_paths:
        
        record=load_document(fp,root_dir)
        
        if any(record.content_hash == r.content_hash for r in corpus):
            
            print('same file content, skipping...')
            continue
        
        corpus.append(record)
    
    return corpus    
    
    
         