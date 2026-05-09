import CryptoJS from 'crypto-js';

export const encryptionUtils = {
  encrypt: (data, key) => {
    try {
      return CryptoJS.AES.encrypt(data, key).toString();
    } catch (error) {
      console.error('Encryption error:', error);
      return data;
    }
  },

  decrypt: (encryptedData, key) => {
    try {
      const bytes = CryptoJS.AES.decrypt(encryptedData, key);
      return bytes.toString(CryptoJS.enc.Utf8);
    } catch (error) {
      console.error('Decryption error:', error);
      return encryptedData;
    }
  },

  generateKey: () => {
    return CryptoJS.lib.WordArray.random(32).toString();
  },

  hashPassword: (password) => {
    return CryptoJS.SHA256(password).toString();
  },
};

export const dateUtils = {
  formatDate: (date) => {
    return new Date(date).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  },

  formatTime: (date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  },

  formatDateTime: (date) => {
    return new Date(date).toLocaleString('en-US');
  },

  isToday: (date) => {
    const today = new Date();
    return new Date(date).toDateString() === today.toDateString();
  },

  isUpcoming: (date) => {
    return new Date(date) > new Date();
  },
};

export const fileUtils = {
  formatFileSize: (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  },

  getFileType: (fileName) => {
    const ext = fileName.split('.').pop().toLowerCase();
    const types = {
      pdf: 'PDF Document',
      doc: 'Word Document',
      docx: 'Word Document',
      txt: 'Text File',
      xlsx: 'Excel Sheet',
      jpg: 'Image',
      png: 'Image',
      gif: 'Image',
    };
    return types[ext] || 'Unknown File';
  },

  isAllowedFile: (fileName, allowedExtensions = ['pdf', 'docx', 'doc', 'txt']) => {
    const ext = fileName.split('.').pop().toLowerCase();
    return allowedExtensions.includes(ext);
  },
};

export const validationUtils = {
  isValidEmail: (email) => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  },

  isValidPassword: (password) => {
    return password.length >= 8;
  },

  isValidURL: (url) => {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
  },
};
