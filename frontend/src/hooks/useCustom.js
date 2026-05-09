import { useEffect } from 'react';
import { useAuthStore } from '../utils/store';
import { useNavigate } from 'react-router-dom';

export const useAuth = () => {
  const { user, accessToken } = useAuthStore();
  const navigate = useNavigate();

  useEffect(() => {
    // Check if user is logged in
    const storedToken = localStorage.getItem('accessToken');
    if (!storedToken && !accessToken) {
      navigate('/login');
    }
  }, [accessToken]);

  return { user, accessToken, isAuthenticated: !!accessToken };
};

export const useLocalStorage = (key, initialValue) => {
  const [storedValue, setStoredValue] = React.useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.log(error);
      return initialValue;
    }
  });

  const setValue = (value) => {
    try {
      const valueToStore =
        value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.log(error);
    }
  };

  return [storedValue, setValue];
};
