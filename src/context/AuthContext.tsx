import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User } from '../types';

interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => boolean;
  loginAdmin: (email: string) => boolean;
  register: (email: string, password: string, name: string, lastName: string, rut: string) => boolean;
  updateUser: (updatedUser: User) => void;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const CURRENT_USER_KEY = 'currentUser';

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  // Cargar usuario del localStorage al iniciar
  const [user, setUser] = useState<User | null>(() => {
    try {
      const storedUser = localStorage.getItem(CURRENT_USER_KEY);
      if (storedUser) {
        return JSON.parse(storedUser);
      }
    } catch (error) {
      console.error('Error cargando usuario del localStorage:', error);
    }
    return null;
  });

  // Guardar usuario en localStorage cuando cambie
  useEffect(() => {
    if (user) {
      localStorage.setItem(CURRENT_USER_KEY, JSON.stringify(user));
    } else {
      localStorage.removeItem(CURRENT_USER_KEY);
    }
  }, [user]);

  const login = (email: string, password: string): boolean => {
    // Verificar si el usuario ya existe
    const storedUsers = localStorage.getItem('users');
    if (storedUsers) {
      const users = JSON.parse(storedUsers);
      const foundUser = users.find((u: any) => u.email === email && u.password === password);
      if (foundUser) {
        setUser({
          id: foundUser.id,
          email: foundUser.email,
          name: foundUser.name,
          lastName: foundUser.lastName,
          rut: foundUser.rut
        });
        return true;
      }
    }
    
    // Si no existe, crear usuario automáticamente para simplificar el demo
    if (email && password && email.includes('@')) {
      const newUser = {
        id: Date.now().toString(),
        email,
        password,
        name: email.split('@')[0], // Usar parte del email como nombre
        lastName: 'Usuario',
        rut: ''
      };

      const users = storedUsers ? JSON.parse(storedUsers) : [];
      users.push(newUser);
      localStorage.setItem('users', JSON.stringify(users));
      
      setUser({
        id: newUser.id,
        email: newUser.email,
        name: newUser.name,
        lastName: newUser.lastName,
        rut: newUser.rut
      });
      return true;
    }
    
    return false;
  };

  const loginAdmin = (email: string): boolean => {
    // Login de administrador con cualquier email
    const adminUser = {
      id: 'admin_' + Date.now().toString(),
      email: email,
      name: 'Administrador',
      lastName: 'Sistema',
      isAdmin: true
    };
    setUser(adminUser);
    // El useEffect guardará automáticamente en localStorage
    return true;
  };

  const register = (email: string, password: string, name: string, lastName: string, rut: string): boolean => {
    const storedUsers = localStorage.getItem('users');
    const users = storedUsers ? JSON.parse(storedUsers) : [];
    
    // Verificar si el usuario ya existe
    const existingUser = users.find((u: any) => u.email === email);
    if (existingUser) {
      return false;
    }

    const newUser = {
      id: Date.now().toString(),
      email,
      password,
      name,
      lastName,
      rut
    };

    users.push(newUser);
    localStorage.setItem('users', JSON.stringify(users));
    
    setUser({
      id: newUser.id,
      email: newUser.email,
      name: newUser.name,
      lastName: newUser.lastName,
      rut: newUser.rut
    });
    return true;
  };

  const updateUser = (updatedUser: User) => {
    setUser(updatedUser);
    
    // Actualizar también en la lista de usuarios si existe
    const storedUsers = localStorage.getItem('users');
    if (storedUsers) {
      const users = JSON.parse(storedUsers);
      const userIndex = users.findIndex((u: any) => u.id === updatedUser.id || u.email === updatedUser.email);
      if (userIndex !== -1) {
        users[userIndex] = {
          ...users[userIndex],
          name: updatedUser.name,
          lastName: updatedUser.lastName,
          email: updatedUser.email,
          rut: updatedUser.rut
        };
        localStorage.setItem('users', JSON.stringify(users));
      }
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem(CURRENT_USER_KEY);
  };

  return (
    <AuthContext.Provider value={{
      user,
      login,
      loginAdmin,
      register,
      updateUser,
      logout,
      isAuthenticated: !!user
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
