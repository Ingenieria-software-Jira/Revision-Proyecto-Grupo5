import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { ArrowLeft, Mail, User, CreditCard, Calendar } from 'lucide-react';
import { userService } from '../services/databaseService';

interface UserProfileProps {
  onNavigate: (view: string) => void;
}

export const UserProfile: React.FC<UserProfileProps> = ({ onNavigate }) => {
  const { user } = useAuth();
  const [purchases, setPurchases] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadUserPurchases = async () => {
      if (!user?.id) {
        setLoading(false);
        return;
      }

      try {
        // Convertir user.id a número si es string
        const userId = typeof user.id === 'string' ? parseInt(user.id, 10) : user.id;
        if (isNaN(userId)) {
          setLoading(false);
          setPurchases([]);
          return;
        }
        
        const userPurchases = await userService.getUserPurchases(userId);
        setPurchases(userPurchases || []);
      } catch (error) {
        console.error('Error cargando compras del usuario:', error);
        setPurchases([]);
      } finally {
        setLoading(false);
      }
    };

    loadUserPurchases();
  }, [user?.id]);

  if (!user) {
    return (
      <div className="min-h-screen bg-background py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <Card>
            <CardContent className="pt-6">
              <p>No hay información de usuario disponible.</p>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <Button
          variant="ghost"
          onClick={() => onNavigate('home')}
          className="mb-6"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Volver al inicio
        </Button>

        <div className="space-y-6">
          {/* Información del Usuario */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <User className="w-5 h-5" />
                Información Personal
              </CardTitle>
              <CardDescription>Datos de tu cuenta</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium text-muted-foreground">Nombre</label>
                  <p className="text-base font-medium">{user.name}</p>
                </div>
                {user.lastName && (
                  <div>
                    <label className="text-sm font-medium text-muted-foreground">Apellido</label>
                    <p className="text-base font-medium">{user.lastName}</p>
                  </div>
                )}
                <div>
                  <label className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                    <Mail className="w-4 h-4" />
                    Email
                  </label>
                  <p className="text-base font-medium">{user.email}</p>
                </div>
                {user.rut && (
                  <div>
                    <label className="text-sm font-medium text-muted-foreground">RUT</label>
                    <p className="text-base font-medium">{user.rut}</p>
                  </div>
                )}
                {user.isAdmin && (
                  <div className="md:col-span-2">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      Administrador
                    </span>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Historial de Compras */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="w-5 h-5" />
                Mis Compras
              </CardTitle>
              <CardDescription>Historial de entradas compradas</CardDescription>
            </CardHeader>
            <CardContent>
              {loading ? (
                <div className="text-center py-8">
                  <p className="text-muted-foreground">Cargando compras...</p>
                </div>
              ) : purchases.length === 0 ? (
                <div className="text-center py-8">
                  <Calendar className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                  <p className="text-muted-foreground">No tienes compras registradas</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {purchases.map((purchase) => (
                    <div
                      key={purchase.id}
                      className="border rounded-lg p-4 hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex justify-between items-start">
                        <div>
                          <h4 className="font-semibold">{purchase.eventName || 'Evento'}</h4>
                          <p className="text-sm text-muted-foreground mt-1">
                            Orden: {purchase.orderNumber}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            Fecha: {new Date(purchase.createdAt).toLocaleDateString('es-CL')}
                          </p>
                        </div>
                        <div className="text-right">
                          <p className="font-semibold text-lg">
                            ${purchase.total?.toLocaleString('es-CL') || '0'}
                          </p>
                          <p className="text-sm text-muted-foreground">
                            {purchase.ticketCount || 0} entrada(s)
                          </p>
                        </div>
                      </div>
                      {purchase.status && (
                        <div className="mt-2">
                          <span
                            className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                              purchase.status === 'completed'
                                ? 'bg-green-100 text-green-800'
                                : 'bg-yellow-100 text-yellow-800'
                            }`}
                          >
                            {purchase.status === 'completed' ? 'Completada' : 'Pendiente'}
                          </span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

