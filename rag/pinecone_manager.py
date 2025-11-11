"""
Pinecone Vector Store Manager
"""
from typing import List, Dict, Any, Optional
import os

# Check if dependencies are available
try:
    from pinecone import Pinecone, ServerlessSpec
    HAS_PINECONE = True
except ImportError:
    HAS_PINECONE = False
    print("Warning: Pinecone not installed. RAG features will be disabled.")

try:
    # Use the new import path
    from langchain_openai import OpenAIEmbeddings
    from langchain_pinecone import PineconeVectorStore
    from langchain_core.documents import Document
    HAS_LANGCHAIN = True
except ImportError:
    try:
        # Fallback to old import
        from langchain_community.embeddings import OpenAIEmbeddings
        from langchain_pinecone import PineconeVectorStore
        from langchain_core.documents import Document
        HAS_LANGCHAIN = True
    except ImportError:
        HAS_LANGCHAIN = False
        print("Warning: LangChain not fully installed. RAG features will be disabled.")


class PineconeManager:
    """Manage Pinecone vector store for RAG"""
    
    def __init__(self):
        self.pc = None
        self.index = None
        self.embeddings = None
        self.vectorstore = None
        self.initialized = False
        self.index_name = None
        self.api_key = None
    
    def initialize(self):
        """Initialize Pinecone connection"""
        if not HAS_PINECONE or not HAS_LANGCHAIN:
            print("Pinecone or LangChain not available. Skipping initialization.")
            return
        
        try:
            # Import settings
            try:
                from config.settings import settings
                self.api_key = settings.PINECONE_API_KEY
                self.index_name = settings.PINECONE_INDEX_NAME
                openai_key = settings.OPENAI_API_KEY
                pinecone_env = settings.PINECONE_ENVIRONMENT
            except:
                # Fallback to environment variables
                self.api_key = os.getenv("PINECONE_API_KEY", "")
                self.index_name = os.getenv("PINECONE_INDEX_NAME", "survey-insights")
                openai_key = os.getenv("OPENAI_API_KEY", "")
                pinecone_env = os.getenv("PINECONE_ENVIRONMENT", "us-east-1")
            
            # Validate API keys
            if not self.api_key:
                print("⚠️ Pinecone API key not set. RAG disabled.")
                print("   Set PINECONE_API_KEY in your .env file")
                return
            
            if not openai_key:
                print("⚠️ OpenAI API key not set. RAG disabled.")
                print("   Set OPENAI_API_KEY in your .env file")
                return
            
            # Set environment variable for langchain_pinecone
            os.environ["PINECONE_API_KEY"] = self.api_key
            
            # Initialize Pinecone
            print(f"🔄 Initializing Pinecone with index: {self.index_name}")
            self.pc = Pinecone(api_key=self.api_key)
            
            # Initialize embeddings
            self.embeddings = OpenAIEmbeddings(
                model="text-embedding-3-small",
                openai_api_key=openai_key
            )
            
            # Check if index exists
            existing_indexes = [index.name for index in self.pc.list_indexes()]
            print(f"📋 Existing indexes: {existing_indexes}")
            
            if self.index_name not in existing_indexes:
                print(f"🔨 Creating Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=1536,  # OpenAI embedding dimension
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region=pinecone_env
                    )
                )
                print(f"✅ Index '{self.index_name}' created")
            else:
                print(f"✅ Using existing index: {self.index_name}")
            
            self.index = self.pc.Index(self.index_name)
            self.initialized = True
            print("✅ Pinecone initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Pinecone: {e}")
            import traceback
            traceback.print_exc()
            self.initialized = False
    
    def index_questionnaire(
        self,
        text_content: str,
        metadata: Optional[Dict[str, Any]] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> int:
        """
        Index questionnaire text
        
        Args:
            text_content: Full questionnaire text
            metadata: Additional metadata
            chunk_size: Chunk size for splitting
            chunk_overlap: Overlap between chunks
            
        Returns:
            Number of chunks indexed
        """
        if not self.initialized:
            print("⚠️ Pinecone not initialized, skipping indexing")
            return 0
        
        try:
            # Simple chunking
            chunks = self._chunk_text(text_content, chunk_size, chunk_overlap)
            print(f"📄 Created {len(chunks)} chunks from questionnaire")
            
            # Create documents
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    'chunk_id': i,
                    'source': 'questionnaire',
                    'chunk_size': len(chunk)
                }
                if metadata:
                    doc_metadata.update(metadata)
                
                documents.append(Document(
                    page_content=chunk,
                    metadata=doc_metadata
                ))
            
            # Index documents with explicit api_key
            print(f"🔄 Indexing {len(documents)} documents...")
            self.vectorstore = PineconeVectorStore.from_documents(
                documents=documents,
                embedding=self.embeddings,
                index_name=self.index_name,
                pinecone_api_key=self.api_key  # Explicitly pass API key
            )
            
            print(f"✅ Successfully indexed {len(documents)} chunks")
            return len(documents)
            
        except Exception as e:
            print(f"❌ Error indexing questionnaire: {e}")
            import traceback
            traceback.print_exc()
            return 0
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Simple text chunking"""
        chunks = []
        paragraphs = text.split('\n\n')
        current_chunk = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            if len(current_chunk) + len(para) > chunk_size and current_chunk:
                chunks.append(current_chunk)
                # Start new chunk with overlap
                if overlap > 0 and len(current_chunk) > overlap:
                    current_chunk = current_chunk[-overlap:] + "\n\n" + para
                else:
                    current_chunk = para
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def search_context(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[Dict[str, Any]] = None
    ) -> List:
        """
        Search for relevant context
        
        Args:
            query: Search query
            k: Number of results
            filter_dict: Metadata filters
            
        Returns:
            List of relevant documents
        """
        if not self.vectorstore:
            print("⚠️ Vector store not initialized")
            return []
        
        try:
            if filter_dict:
                results = self.vectorstore.similarity_search(
                    query, 
                    k=k, 
                    filter=filter_dict
                )
            else:
                results = self.vectorstore.similarity_search(query, k=k)
            
            print(f"🔍 Found {len(results)} relevant documents")
            return results
            
        except Exception as e:
            print(f"❌ Error searching context: {e}")
            return []
    
    def search_with_scores(
        self,
        query: str,
        k: int = 5
    ) -> List[tuple]:
        """
        Search with similarity scores
        
        Args:
            query: Search query
            k: Number of results
            
        Returns:
            List of (document, score) tuples
        """
        if not self.vectorstore:
            return []
        
        try:
            results = self.vectorstore.similarity_search_with_score(query, k=k)
            return results
        except Exception as e:
            print(f"❌ Error searching with scores: {e}")
            return []
    
    def delete_index(self):
        """Delete the entire index"""
        if self.initialized and self.pc:
            try:
                self.pc.delete_index(self.index_name)
                self.initialized = False
                print(f"🗑️ Index '{self.index_name}' deleted")
            except Exception as e:
                print(f"❌ Error deleting index: {e}")