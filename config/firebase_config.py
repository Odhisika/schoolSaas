"""
Firebase Firestore Database Connection and Utilities
"""
import firebase_admin
from firebase_admin import credentials, firestore, storage
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# Initialize Firebase
try:
    if settings.FIREBASE_CREDENTIALS_PATH:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred, {
            'storageBucket': settings.FIREBASE_STORAGE_BUCKET,
            'projectId': settings.FIREBASE_PROJECT_ID
        })
        logger.info("Firebase initialized successfully")
    else:
        logger.warning("Firebase credentials not provided")
except Exception as e:
    logger.error(f"Firebase initialization error: {e}")

# Firestore client
db = firestore.client() if firebase_admin._apps else None

# Storage bucket
bucket = storage.bucket() if firebase_admin._apps else None


class FirestoreDB:
    """Helper class for Firestore operations"""
    
    def __init__(self):
        self.db = db
    
    def get_collection(self, collection_name):
        """Get a collection reference"""
        if not self.db:
            raise ValueError("Firestore not initialized")
        return self.db.collection(collection_name)
    
    def get_document(self, collection_name, doc_id):
        """Get a document by ID"""
        doc_ref = self.get_collection(collection_name).document(doc_id)
        doc = doc_ref.get()
        if doc.exists:
            data = doc.to_dict()
            data['id'] = doc.id
            return data
        return None
    
    def add_document(self, collection_name, data):
        """Add a new document"""
        doc_ref = self.get_collection(collection_name).document()
        doc_ref.set(data)
        return doc_ref.id
    
    def update_document(self, collection_name, doc_id, data):
        """Update an existing document"""
        doc_ref = self.get_collection(collection_name).document(doc_id)
        doc_ref.update(data)
        return doc_id
    
    def delete_document(self, collection_name, doc_id):
        """Delete a document"""
        self.get_collection(collection_name).document(doc_id).delete()
        return True
    
    def query_documents(self, collection_name, filters=None, order_by=None, limit=None):
        """Query documents with filters"""
        query = self.get_collection(collection_name)
        
        if filters:
            for field, operator, value in filters:
                query = query.where(field, operator, value)
        
        if order_by:
            field, direction = order_by
            query = query.order_by(field, direction=direction)
        
        if limit:
            query = query.limit(limit)
        
        docs = query.stream()
        results = []
        for doc in docs:
            data = doc.to_dict()
            data['id'] = doc.id
            results.append(data)
        
        return results
    
    def get_tenant_collection(self, school_id, subcollection):
        """Get a subcollection for a specific school (tenant)"""
        return self.db.collection('schools').document(school_id).collection(subcollection)
    
    def get_tenant_document(self, school_id, subcollection, doc_id):
        """Get a document from a school's subcollection"""
        doc_ref = self.get_tenant_collection(school_id, subcollection).document(doc_id)
        doc = doc_ref.get()
        if doc.exists:
            data = doc.to_dict()
            data['id'] = doc.id
            return data
        return None
    
    def add_tenant_document(self, school_id, subcollection, data):
        """Add a document to a school's subcollection"""
        doc_ref = self.get_tenant_collection(school_id, subcollection).document()
        doc_ref.set(data)
        return doc_ref.id
    
    def update_tenant_document(self, school_id, subcollection, doc_id, data):
        """Update a document in a school's subcollection"""
        doc_ref = self.get_tenant_collection(school_id, subcollection).document(doc_id)
        doc_ref.update(data)
        return doc_id
    
    def delete_tenant_document(self, school_id, subcollection, doc_id):
        """Delete a document from a school's subcollection"""
        self.get_tenant_collection(school_id, subcollection).document(doc_id).delete()
        return True
    
    def query_tenant_documents(self, school_id, subcollection, filters=None, order_by=None, limit=None):
        """Query documents in a school's subcollection"""
        query = self.get_tenant_collection(school_id, subcollection)
        
        if filters:
            for field, operator, value in filters:
                query = query.where(field, operator, value)
        
        if order_by:
            field, direction = order_by
            query = query.order_by(field, direction=direction)
        
        if limit:
            query = query.limit(limit)
        
        docs = query.stream()
        results = []
        for doc in docs:
            data = doc.to_dict()
            data['id'] = doc.id
            results.append(data)
        
        return results
    
    def batch_write(self, operations):
        """Perform batch write operations"""
        batch = self.db.batch()
        
        for operation in operations:
            op_type = operation.get('type')
            collection = operation.get('collection')
            doc_id = operation.get('doc_id')
            data = operation.get('data')
            
            if op_type == 'set':
                doc_ref = self.get_collection(collection).document(doc_id)
                batch.set(doc_ref, data)
            elif op_type == 'update':
                doc_ref = self.get_collection(collection).document(doc_id)
                batch.update(doc_ref, data)
            elif op_type == 'delete':
                doc_ref = self.get_collection(collection).document(doc_id)
                batch.delete(doc_ref)
        
        batch.commit()
        return True


class FirebaseStorage:
    """Helper class for Firebase Storage operations"""
    
    def __init__(self):
        self.bucket = bucket
    
    def upload_file(self, file_path, destination_path):
        """Upload a file to Firebase Storage"""
        if not self.bucket:
            raise ValueError("Firebase Storage not initialized")
        
        blob = self.bucket.blob(destination_path)
        blob.upload_from_filename(file_path)
        blob.make_public()
        return blob.public_url
    
    def upload_from_file(self, file_object, destination_path, content_type=None):
        """Upload from a file object"""
        if not self.bucket:
            raise ValueError("Firebase Storage not initialized")
        
        blob = self.bucket.blob(destination_path)
        blob.upload_from_file(file_object, content_type=content_type)
        blob.make_public()
        return blob.public_url
    
    def delete_file(self, file_path):
        """Delete a file from Firebase Storage"""
        if not self.bucket:
            raise ValueError("Firebase Storage not initialized")
        
        blob = self.bucket.blob(file_path)
        blob.delete()
        return True
    
    def get_public_url(self, file_path):
        """Get public URL for a file"""
        if not self.bucket:
            raise ValueError("Firebase Storage not initialized")
        
        blob = self.bucket.blob(file_path)
        return blob.public_url


# Initialize instances
firestore_db = FirestoreDB() if db else None
firebase_storage = FirebaseStorage() if bucket else None
