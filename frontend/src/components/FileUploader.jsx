import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File, X } from 'lucide-react';
import { fileUtils } from '../utils/helpers';
import '../styles/dropzone.css';

export const FileUploader = ({ 
  onFileSelected, 
  acceptedTypes = ['pdf', 'docx', 'doc', 'txt'],
  maxSize = 52428800 // 50MB
}) => {
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    setError(null);

    if (acceptedFiles.length === 0) {
      setError('Invalid file type');
      return;
    }

    const file = acceptedFiles[0];

    // Check file size
    if (file.size > maxSize) {
      setError(`File size exceeds ${fileUtils.formatFileSize(maxSize)}`);
      return;
    }

    // Check file type
    const ext = file.name.split('.').pop().toLowerCase();
    if (!acceptedTypes.includes(ext)) {
      setError(`Only ${acceptedTypes.join(', ')} files are allowed`);
      return;
    }

    setPreview({
      name: file.name,
      size: file.size,
      type: fileUtils.getFileType(file.name),
    });

    onFileSelected(file);
  }, [acceptedTypes, maxSize]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop });

  return (
    <div>
      <div
        {...getRootProps()}
        className={`dropzone ${isDragActive ? 'active' : ''}`}
      >
        <input {...getInputProps()} />
        <Upload size={40} />
        <p>Drag and drop files here, or click to select</p>
        <span className="text-sm text-gray-500">
          Supported: {acceptedTypes.join(', ')} (max {fileUtils.formatFileSize(maxSize)})
        </span>
      </div>

      {error && (
        <div className="mt-4 p-3 bg-red-100 text-red-700 rounded-lg">
          {error}
        </div>
      )}

      {preview && (
        <div className="mt-4 p-4 bg-gray-100 rounded-lg flex items-center justify-between">
          <div className="flex items-center gap-3">
            <File size={24} />
            <div>
              <p className="font-medium">{preview.name}</p>
              <p className="text-sm text-gray-600">
                {preview.type} • {fileUtils.formatFileSize(preview.size)}
              </p>
            </div>
          </div>
          <button
            onClick={() => setPreview(null)}
            className="text-gray-400 hover:text-gray-600"
          >
            <X size={20} />
          </button>
        </div>
      )}
    </div>
  );
};
