import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { ArrowLeft, Mail, User, CreditCard, Calendar, Edit, Save, X, MapPin, Clock, DollarSign } from 'lucide-react';
import { userService } from '../services/databaseService';
import { eventosPublicosService } from '../services/apiClient';

interface UserProfileProps {
  onNavigate: (view: string) => void;
}

export const UserProfile: React.FC<UserProfileProps> = ({ onNavigate }) => {
  const { user, updateUser } = useAuth();
  const [purchases, setPurchases] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [editedUser, setEditedUser] = useState({
    name: user?.name || '',
    lastName: user?.lastName || '',
    email: user?.email || '',
    rut: user?.rut || ''
  });

  useEffect(() => {
    if (user) {
      setEditedUser({
        name: user.name || '',
        lastName: user.lastName || '',
        email: user.email || '',
        rut: user.rut || ''
      });
    }
  }, [user]);

  useEffect(() => {
    const loadUserPurchases = async () => {
      if (!user?.id) {
        console.log('No hay usuario, cargando desde localStorage');
        setLoading(false);
        // Intentar cargar desde localStorage
        try {
          const localPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
          const userPurchases = localPurchases.filter((p: any) => 
            p.userId === user?.id || p.userEmail === user?.email || p.user?.email === user?.email
          );
          setPurchases(userPurchases || []);
        } catch (e) {
          setPurchases([]);
        }
        return;
      }

      console.log('Cargando compras para usuario:', user.id, user.email);

      try {
        // Intentar primero con la API
        let userPurchases: any[] = [];
        
        // Convertir user.id a número si es string
        const userId = typeof user.id === 'string' ? parseInt(user.id, 10) : user.id;
        
        if (!isNaN(userId)) {
          try {
            console.log('Intentando obtener compras de la API para userId:', userId);
            userPurchases = await userService.getUserPurchases(userId);
            console.log('Compras obtenidas de la API:', userPurchases);
          } catch (apiError) {
            console.warn('Error obteniendo compras de la API, usando localStorage:', apiError);
          }
        }

        // Si no hay compras de la API, intentar localStorage
        if (!userPurchases || userPurchases.length === 0) {
          console.log('Buscando compras en localStorage...');
          const localPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
          console.log('Todas las compras en localStorage:', localPurchases);
          
          userPurchases = localPurchases.filter((p: any) => {
            // Buscar por múltiples criterios
            const matches = 
              p.userId === user.id || 
              p.userId === userId ||
              p.user_id === user.id ||
              p.user_id === userId ||
              p.userEmail === user.email ||
              p.user_email === user.email ||
              p.user?.email === user.email ||
              (p.user && (p.user.id === user.id || p.user.email === user.email));
            if (matches) {
              console.log('✅ Compra encontrada:', {
                orderNumber: p.orderNumber || p.order_number,
                userId: p.userId || p.user_id,
                userEmail: p.userEmail || p.user_email,
                eventId: p.eventId || p.event_id
              });
            }
            return matches;
          });
          
          // Si aún no hay compras, intentar buscar sin filtro para debug
          if (userPurchases.length === 0 && localPurchases.length > 0) {
            console.log('⚠️ No se encontraron compras con filtro. Todas las compras:', localPurchases);
            console.log('🔍 Usuario actual:', { id: user.id, email: user.email });
          }
          console.log('Compras filtradas de localStorage:', userPurchases);
        }

        setPurchases(userPurchases || []);
      } catch (error) {
        console.error('Error cargando compras del usuario:', error);
        // Fallback final a localStorage
        try {
          const localPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
          const userPurchases = localPurchases.filter((p: any) => 
            p.userId === user.id || 
            p.userId === parseInt(user.id, 10) ||
            p.userEmail === user.email ||
            p.user?.email === user.email
          );
          setPurchases(userPurchases || []);
        } catch (e) {
          console.error('Error en fallback:', e);
          setPurchases([]);
        }
      } finally {
        setLoading(false);
      }
    };

    loadUserPurchases();
  }, [user?.id, user?.email]);

  const handleSaveProfile = () => {
    if (updateUser) {
      updateUser({
        ...user!,
        name: editedUser.name,
        lastName: editedUser.lastName,
        email: editedUser.email,
        rut: editedUser.rut
      });
    }
    setIsEditing(false);
  };

  const handleCancelEdit = () => {
    setEditedUser({
      name: user?.name || '',
      lastName: user?.lastName || '',
      email: user?.email || '',
      rut: user?.rut || ''
    });
    setIsEditing(false);
  };

  const loadEventDetails = async (eventId: string) => {
    try {
      const response = await eventosPublicosService.obtenerEvento(eventId);
      return response.event;
    } catch (error) {
      console.error('Error cargando detalles del evento:', error);
      return null;
    }
  };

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
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2">
                    <User className="w-5 h-5" />
                    Información Personal
                  </CardTitle>
                  <CardDescription>Datos de tu cuenta</CardDescription>
                </div>
                {!isEditing ? (
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setIsEditing(true)}
                    className="flex items-center gap-2"
                  >
                    <Edit className="w-4 h-4" />
                    Editar
                  </Button>
                ) : (
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleCancelEdit}
                      className="flex items-center gap-2"
                    >
                      <X className="w-4 h-4" />
                      Cancelar
                    </Button>
                    <Button
                      size="sm"
                      onClick={handleSaveProfile}
                      className="flex items-center gap-2"
                    >
                      <Save className="w-4 h-4" />
                      Guardar
                    </Button>
                  </div>
                )}
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="name">Nombre</Label>
                  {isEditing ? (
                    <Input
                      id="name"
                      value={editedUser.name}
                      onChange={(e) => setEditedUser({ ...editedUser, name: e.target.value })}
                      className="mt-1"
                    />
                  ) : (
                    <p className="text-base font-medium mt-1">{user.name}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="lastName">Apellido</Label>
                  {isEditing ? (
                    <Input
                      id="lastName"
                      value={editedUser.lastName}
                      onChange={(e) => setEditedUser({ ...editedUser, lastName: e.target.value })}
                      className="mt-1"
                    />
                  ) : (
                    <p className="text-base font-medium mt-1">{user.lastName || 'No especificado'}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="email" className="flex items-center gap-2">
                    <Mail className="w-4 h-4" />
                    Email
                  </Label>
                  {isEditing ? (
                    <Input
                      id="email"
                      type="email"
                      value={editedUser.email}
                      onChange={(e) => setEditedUser({ ...editedUser, email: e.target.value })}
                      className="mt-1"
                    />
                  ) : (
                    <p className="text-base font-medium mt-1">{user.email}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="rut">RUT</Label>
                  {isEditing ? (
                    <Input
                      id="rut"
                      value={editedUser.rut}
                      onChange={(e) => setEditedUser({ ...editedUser, rut: e.target.value })}
                      placeholder="12345678-9"
                      className="mt-1"
                    />
                  ) : (
                    <p className="text-base font-medium mt-1">{user.rut || 'No especificado'}</p>
                  )}
                </div>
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

          {/* Mis Reservas/Compras */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="w-5 h-5" />
                Mis Reservas
              </CardTitle>
              <CardDescription>Historial de entradas compradas</CardDescription>
            </CardHeader>
            <CardContent>
              {loading ? (
                <div className="text-center py-8">
                  <p className="text-muted-foreground">Cargando reservas...</p>
                </div>
              ) : purchases.length === 0 ? (
                <div className="text-center py-8">
                  <Calendar className="w-12 h-12 mx-auto text-muted-foreground mb-4" />
                  <p className="text-muted-foreground mb-2">No tienes reservas registradas</p>
                  <p className="text-xs text-muted-foreground mb-4">
                    {user?.email ? `Usuario: ${user.email}` : ''}
                  </p>
                  <div className="flex flex-col gap-2 items-center">
                    <Button
                      variant="outline"
                      onClick={() => {
                        // Debug: mostrar todas las compras en localStorage
                        const allPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
                        console.log('🔍 DEBUG - Todas las compras en localStorage:', allPurchases);
                        console.log('🔍 DEBUG - Usuario actual:', { id: user?.id, email: user?.email });
                        alert(`Compras en localStorage: ${allPurchases.length}\nRevisa la consola (F12) para más detalles`);
                        // Recargar compras
                        window.location.reload();
                      }}
                      className="mt-4"
                    >
                      🔍 Verificar compras (Debug)
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => onNavigate('home')}
                    >
                      Explorar eventos
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="space-y-4">
                  <p className="text-sm text-muted-foreground mb-2">
                    {purchases.length} reserva{purchases.length !== 1 ? 's' : ''} encontrada{purchases.length !== 1 ? 's' : ''}
                  </p>
                  {purchases.map((purchase, index) => (
                    <ReservationCard
                      key={purchase.id || purchase.orderNumber || `purchase-${index}`}
                      purchase={purchase}
                      onNavigate={onNavigate}
                      onPurchaseUpdate={() => {
                        // Recargar compras cuando se actualiza una
                        const loadUserPurchases = async () => {
                          if (!user?.id) return;
                          try {
                            const userId = typeof user.id === 'string' ? parseInt(user.id, 10) : user.id;
                            if (!isNaN(userId)) {
                              const userPurchases = await userService.getUserPurchases(userId);
                              setPurchases(userPurchases || []);
                            } else {
                              const localPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
                              const filtered = localPurchases.filter((p: any) => 
                                p.userId === user.id || 
                                p.userId === parseInt(user.id, 10) ||
                                p.userEmail === user.email
                              );
                              setPurchases(filtered);
                            }
                          } catch (error) {
                            const localPurchases = JSON.parse(localStorage.getItem('purchases') || '[]');
                            const filtered = localPurchases.filter((p: any) => 
                              p.userId === user.id || 
                              p.userEmail === user.email
                            );
                            setPurchases(filtered);
                          }
                        };
                        loadUserPurchases();
                      }}
                    />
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

// Componente para mostrar cada reserva
const ReservationCard: React.FC<{
  purchase: any;
  onNavigate: (view: string) => void;
  onPurchaseUpdate?: () => void;
}> = ({ purchase, onNavigate, onPurchaseUpdate }) => {
  const [eventDetails, setEventDetails] = useState<any>(null);
  const [loadingEvent, setLoadingEvent] = useState(true);
  const [isCancelling, setIsCancelling] = useState(false);
  const [isRefunding, setIsRefunding] = useState(false);
  const [showCancelConfirm, setShowCancelConfirm] = useState(false);
  const [showRefundConfirm, setShowRefundConfirm] = useState(false);

  useEffect(() => {
    const loadEvent = async () => {
      // Intentar obtener eventId de diferentes formas
      const eventId = purchase.eventId || purchase.event?.id || purchase.event_id;
      
      console.log('Cargando evento para compra:', purchase.orderNumber || purchase.id, 'eventId:', eventId);
      
      if (eventId) {
        try {
          const event = await eventosPublicosService.obtenerEvento(eventId);
          setEventDetails(event.event);
          console.log('Evento cargado:', event.event);
        } catch (error) {
          console.error('Error cargando evento:', error);
          // Si hay datos del evento en la compra, usarlos
          if (purchase.event) {
            setEventDetails(purchase.event);
          }
        } finally {
          setLoadingEvent(false);
        }
      } else {
        // Si no hay eventId, intentar usar datos del evento si están en la compra
        if (purchase.event) {
          setEventDetails(purchase.event);
        }
        setLoadingEvent(false);
      }
    };
    loadEvent();
  }, [purchase.eventId, purchase.event?.id, purchase.event_id]);

  const handleCancelPurchase = async () => {
    if (!showCancelConfirm) {
      setShowCancelConfirm(true);
      return;
    }

    setIsCancelling(true);
    try {
      const purchaseId = purchase.id;
      const API_BASE_URL = 'http://localhost:5001/api';

      // Intentar cancelar en la API
      try {
        const response = await fetch(`${API_BASE_URL}/purchases/${purchaseId}/status`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ status: 'cancelled' }),
        });

        if (response.ok) {
          console.log('✅ Compra cancelada en la API');
        }
      } catch (apiError) {
        console.warn('Error cancelando en API, actualizando localStorage:', apiError);
      }

      // Actualizar en localStorage
      const purchases = JSON.parse(localStorage.getItem('purchases') || '[]');
      const updatedPurchases = purchases.map((p: any) => {
        if (p.id === purchaseId || p.orderNumber === purchase.orderNumber) {
          return { ...p, status: 'cancelled' };
        }
        return p;
      });
      localStorage.setItem('purchases', JSON.stringify(updatedPurchases));

      alert('Reserva cancelada exitosamente');
      setShowCancelConfirm(false);
      
      // Recargar compras
      if (onPurchaseUpdate) {
        onPurchaseUpdate();
      } else {
        window.location.reload();
      }
    } catch (error) {
      console.error('Error cancelando compra:', error);
      alert('Error al cancelar la reserva. Por favor, intenta nuevamente.');
    } finally {
      setIsCancelling(false);
    }
  };

  const handleRefund = async () => {
    if (!showRefundConfirm) {
      setShowRefundConfirm(true);
      return;
    }

    setIsRefunding(true);
    try {
      const purchaseId = purchase.id;
      const API_BASE_URL = 'http://localhost:5001/api';

      // Intentar procesar reembolso en la API
      try {
        const response = await fetch(`${API_BASE_URL}/purchases/${purchaseId}/status`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ status: 'refunded' }),
        });

        if (response.ok) {
          console.log('✅ Reembolso procesado en la API');
        }
      } catch (apiError) {
        console.warn('Error procesando reembolso en API, actualizando localStorage:', apiError);
      }

      // Actualizar en localStorage
      const purchases = JSON.parse(localStorage.getItem('purchases') || '[]');
      const updatedPurchases = purchases.map((p: any) => {
        if (p.id === purchaseId || p.orderNumber === purchase.orderNumber) {
          return { ...p, status: 'refunded' };
        }
        return p;
      });
      localStorage.setItem('purchases', JSON.stringify(updatedPurchases));

      alert('Reembolso procesado exitosamente. El dinero será devuelto a tu método de pago en 5-7 días hábiles.');
      setShowRefundConfirm(false);
      
      // Recargar compras
      if (onPurchaseUpdate) {
        onPurchaseUpdate();
      } else {
        window.location.reload();
      }
    } catch (error) {
      console.error('Error procesando reembolso:', error);
      alert('Error al procesar el reembolso. Por favor, intenta nuevamente.');
    } finally {
      setIsRefunding(false);
    }
  };

  const isCancelled = purchase.status === 'cancelled' || purchase.status === 'refunded' || purchase.status === 'Cancelada';
  
  // Debug: verificar el estado de la reserva
  console.log('Reserva:', {
    id: purchase.id,
    orderNumber: purchase.orderNumber,
    status: purchase.status,
    isCancelled: isCancelled
  });

  const eventImage = eventDetails?.image || purchase.event?.image || purchase.eventImage || 'https://images.unsplash.com/photo-1543147012-c049aefea8a0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxjb25jZXJ0JTIwY3Jvd2QlMjBmZXN0aXZhbHxlbnwxfHx8fDE3NTk1MjczMDV8MA&ixlib=rb-4.1.0&q=80&w=1080';

  return (
    <div className="border rounded-lg overflow-hidden hover:bg-accent/50 transition-colors">
      <div className="flex flex-col md:flex-row">
        {/* Imagen del evento */}
        <div className="w-32 h-32 flex-shrink-0">
          <img
            src={eventImage}
            alt={eventDetails?.title || purchase.eventName || 'Evento'}
            className="w-full h-full object-cover"
            onError={(e) => {
              (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1543147012-c049aefea8a0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxjb25jZXJ0JTIwY3Jvd2QlMjBmZXN0aXZhbHxlbnwxfHx8fDE3NTk1MjczMDV8MA&ixlib=rb-4.1.0&q=80&w=1080';
            }}
          />
        </div>
        
        {/* Contenido de la reserva */}
        <div className="flex flex-col md:flex-row flex-1 md:justify-between gap-4 p-4">
          <div className="flex-1">
          {loadingEvent ? (
            <div className="animate-pulse">
              <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
            </div>
          ) : (
            <>
              <h4 className="font-semibold text-lg mb-2">
                {eventDetails?.title || purchase.eventName || 'Evento'}
              </h4>
              {eventDetails?.artist && (
                <p className="text-sm text-muted-foreground mb-2">
                  {eventDetails.artist}
                </p>
              )}
              <div className="space-y-1 text-sm text-muted-foreground">
                {eventDetails?.date && (
                  <div className="flex items-center gap-2">
                    <Calendar className="w-4 h-4" />
                    <span>{eventDetails.date} {eventDetails.time && `- ${eventDetails.time}`}</span>
                  </div>
                )}
                {eventDetails?.venue && (
                  <div className="flex items-center gap-2">
                    <MapPin className="w-4 h-4" />
                    <span>{eventDetails.venue}, {eventDetails.location}</span>
                  </div>
                )}
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4" />
                  <span>
                    Reservado: {new Date(purchase.purchaseDate || purchase.createdAt || Date.now()).toLocaleDateString('es-CL', {
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric'
                    })}
                  </span>
                </div>
              </div>
            </>
          )}
        </div>
        <div className="text-right md:text-left md:min-w-[180px] space-y-2">
          <p className="font-semibold text-lg mb-1">
            ${(purchase.totalPrice || purchase.total || purchase.total_price || 0).toLocaleString('es-CL')}
          </p>
          <p className="text-sm text-muted-foreground mb-2">
            {purchase.quantity || purchase.ticketCount || 0} entrada(s)
          </p>
          <p className="text-xs text-muted-foreground mb-2">
            Orden: {purchase.orderNumber || purchase.order_number || purchase.id}
          </p>
          {purchase.status && (
            <span
              className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                purchase.status === 'completed'
                  ? 'bg-green-100 text-green-800'
                  : purchase.status === 'pending'
                  ? 'bg-yellow-100 text-yellow-800'
                  : purchase.status === 'cancelled'
                  ? 'bg-red-100 text-red-800'
                  : purchase.status === 'refunded'
                  ? 'bg-orange-100 text-orange-800'
                  : 'bg-gray-100 text-gray-800'
              }`}
            >
              {purchase.status === 'completed' ? 'Completada' : 
               purchase.status === 'pending' ? 'Pendiente' : 
               purchase.status === 'cancelled' ? 'Cancelada' :
               purchase.status === 'refunded' ? 'Reembolsada' :
               purchase.status || 'Completada'}
            </span>
          )}
          {(eventDetails || purchase.eventId || purchase.event_id) && (
            <Button
              variant="outline"
              size="sm"
              className="mt-2 w-full"
              onClick={() => {
                const eventId = eventDetails?.id || purchase.eventId || purchase.event_id;
                if (eventId) {
                  onNavigate('event', eventId);
                }
              }}
            >
              Ver evento
            </Button>
          )}
          
          {/* Botones de acción - Solo mostrar si no está cancelada */}
          {!isCancelled ? (
            <div className="flex flex-col gap-2 mt-2">
              {showCancelConfirm ? (
                <div className="space-y-2">
                  <p className="text-xs text-red-600 font-medium">
                    ¿Confirmar cancelación?
                  </p>
                  <div className="flex gap-2">
                    <Button
                      variant="destructive"
                      size="sm"
                      onClick={handleCancelPurchase}
                      disabled={isCancelling}
                      className="flex-1"
                    >
                      {isCancelling ? 'Cancelando...' : 'Sí, cancelar'}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setShowCancelConfirm(false)}
                      className="flex-1"
                    >
                      No
                    </Button>
                  </div>
                </div>
              ) : showRefundConfirm ? (
                <div className="space-y-2">
                  <p className="text-xs text-orange-600 font-medium">
                    ¿Confirmar reembolso?
                  </p>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleRefund}
                      disabled={isRefunding}
                      className="flex-1"
                    >
                      {isRefunding ? 'Procesando...' : 'Sí, reembolsar'}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setShowRefundConfirm(false)}
                      className="flex-1"
                    >
                      No
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleRefund}
                    disabled={isRefunding}
                    className="w-full"
                  >
                    <DollarSign className="w-4 h-4 mr-2" />
                    Reembolso
                  </Button>
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={handleCancelPurchase}
                    disabled={isCancelling}
                    className="w-full"
                  >
                    <X className="w-4 h-4 mr-2" />
                    Cancelar
                  </Button>
                </div>
              )}
            </div>
          ) : null}
          
          {isCancelled && (
            <p className="text-xs text-muted-foreground mt-2">
              Esta reserva ha sido cancelada
            </p>
          )}
        </div>
        </div>
      </div>
    </div>
  );
};
