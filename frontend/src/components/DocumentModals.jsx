import React, { useState, useEffect } from 'react';
import { Modal, Button } from './Common';
import { FileUploader } from './FileUploader';

export const UploadDocumentModal = ({ isOpen, onClose, onSubmit, isLoading }) => {
  const [selectedFile, setSelectedFile] = useState(null);

  useEffect(() => {
    if (!isOpen) {
      setSelectedFile(null);
    }
  }, [isOpen]);

  const handleUpload = () => {
    if (selectedFile) {
      onSubmit(selectedFile);
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Upload Document"
      actions={
        <>
          <Button variant="secondary" onClick={onClose} disabled={isLoading}>
            Cancel
          </Button>
          <Button 
            variant="primary" 
            onClick={handleUpload} 
            disabled={!selectedFile || isLoading}
          >
            {isLoading ? 'Uploading...' : 'Upload & Analyze'}
          </Button>
        </>
      }
    >
      <div className="text-slate-900">
        <p className="mb-4 text-sm text-gray-600">
          Upload a document to start AI-powered analysis. We'll automatically extract summaries, key points, and entities.
        </p>
        <FileUploader onFileSelected={setSelectedFile} />
      </div>
    </Modal>
  );
};