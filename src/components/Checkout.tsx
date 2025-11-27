import { useState, useEffect, useCallback } from 'react';
import { events } from '../data/events';
import { useAuth } from '../context/AuthContext';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { ArrowLeft, Minus, Plus, CreditCard, Loader2 } from 'lucide-react';
import {
  generateOrderNumber,
  formatPurchaseDate,
} from '../services/emailService';
import { processCompletePurchase } from '../services/databaseService';
import { PurchaseDetails } from '../types/emailTypes';
import { Purchase, EmailStatus, Event } from '../types';
import { eventosPublicosService } from '../services/apiClient';

interface CheckoutProps {
  eventId: string;
  onNavigate: (view: string, eventId?: string, purchaseData?: Purchase) => void;
}

export const Checkout: React.FC<CheckoutProps> = ({ eventId, onNavigate }) => {
  const { user } = useAuth();
  const [event, setEvent] = useState<Event | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [isProcessing, setIsProcessing] = useState(false);
  const [emailStatus, setEmailStatus] = useState<EmailStatus>({ sent: false });
  const [stockWarning, setStockWarning] = useState<string | null>(null);
  const [isCheckingStock, setIsCheckingStock] = useState(false);

  // Función para verificar stock en tiempo real
  const checkStockAvailability = useCallback(async (): Promise<number | null> => {
    if (!eventId) return null;
    
    try {
      setIsCheckingStock(true);
      const response = await eventosPublicosService.obtenerEvento(eventId);
      
      if (response.success && response.event) {
        const availableStock = response.event.availableTickets || 0;
        
        // Actualizar el stock del evento local
        setEvent((prevEvent) => {
          if (prevEvent) {
            return {
              ...prevEvent,
              availableTickets: availableStock
            };
          }
          return prevEvent;
        });
        
        return availableStock;
      }
      return null;
    } catch (err) {
      console.error('Error verificando stock:', err);
      return null;
    } finally {
      setIsCheckingStock(false);
    }
  }, [eventId]);

  // Cargar evento desde la API
  useEffect(() => {
    const loadEvent = async () => {
      setLoading(true);
      setError(null);
      
      try {
        // Primero intentar obtener desde la API
        const response = await eventosPublicosService.obtenerEvento(eventId);
        
        if (response.success && response.event) {
          // Convertir el evento de la API al formato del frontend
          const eventFromAPI: Event = {
            id: response.event.id,
            title: response.event.title,
            artist: response.event.artist,
            date: response.event.date,
            time: response.event.time || '',
            venue: response.event.venue,
            location: response.event.location,
            price: response.event.price,
            image: response.event.image || 'https://images.unsplash.com/photo-1543147012-c049aefea8a0?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w3Nzg4Nzd8MHwxfHNlYXJjaHwxfHxjb25jZXJ0JTIwY3Jvd2QlMjBmZXN0aXZhbHxlbnwxfHx8fDE3NTk1MjczMDV8MA&ixlib=rb-4.1.0&q=80&w=1080',
            description: response.event.description || '',
            category: response.event.category || 'General',
            availableTickets: response.event.availableTickets
          };
          
          setEvent(eventFromAPI);
        } else {
          throw new Error('Evento no encontrado en la API');
        }
      } catch (err) {
        console.error('Error cargando evento desde API:', err);
        // Fallback: buscar en eventos estáticos
        const fallbackEvent = events.find(e => e.id === eventId);
        if (fallbackEvent) {
          setEvent(fallbackEvent);
          setError('⚠️ Mostrando evento de demostración. El evento de la API no está disponible.');
        } else {
          setError('Evento no encontrado');
        }
      } finally {
        setLoading(false);
      }
    };

    loadEvent();
  }, [eventId]);

  // Verificar stock periódicamente mientras el usuario está en checkout
  useEffect(() => {
    if (!event || loading) return;

    // Verificar stock cada 10 segundos
    const stockCheckInterval = setInterval(async () => {
      const currentStock = await checkStockAvailability();
      
      if (currentStock !== null) {
        setQuantity((prevQuantity) => {
          // Si el stock cambió y es menor que la cantidad seleccionada, ajustar
          if (currentStock < prevQuantity) {
            setStockWarning(`⚠️ Solo quedan ${currentStock} entradas disponibles. Se ajustó tu cantidad.`);
            return Math.min(prevQuantity, currentStock);
          } else if (currentStock < 5) {
            setStockWarning(`⚠️ Quedan pocas entradas disponibles (${currentStock}). Completa tu compra pronto.`);
          } else {
            setStockWarning(null);
          }
          return prevQuantity;
        });
      }
    }, 10000); // Verificar cada 10 segundos

    return () => clearInterval(stockCheckInterval);
  }, [event, loading, checkStockAvailability]);

  if (loading) {
    return (
      <div className="min-h-screen bg-background py-8 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4" />
          <p className="text-muted-foreground">Cargando evento...</p>
        </div>
      </div>
    );
  }

  if (!event) {
    return (
      <div className="min-h-screen bg-background py-8 flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">{error || 'Evento no encontrado'}</p>
          <Button onClick={() => onNavigate('home')} variant="outline">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Volver a eventos
          </Button>
        </div>
      </div>
    );
  }

  const totalPrice = event.price * quantity;

  const handleIncreaseQuantity = async () => {
    if (!event) return;
    
    // Verificar stock antes de aumentar
    const currentStock = await checkStockAvailability();
    const maxAvailable = currentStock !== null ? currentStock : event.availableTickets;
    
    if (quantity < maxAvailable && quantity < 10) {
      setQuantity(quantity + 1);
      setStockWarning(null);
    } else if (quantity >= maxAvailable) {
      setStockWarning(`⚠️ Solo hay ${maxAvailable} entradas disponibles.`);
    }
  };

  const handleDecreaseQuantity = () => {
    if (quantity > 1) {
      setQuantity(quantity - 1);
    }
  };

  const handlePayment = async () => {
    if (!user || !event) return;

    // Validar stock antes de procesar el pago
    setIsProcessing(true);
    setError(null);
    setStockWarning(null);

    try {
      // Verificar stock en tiempo real antes de procesar
      const currentStock = await checkStockAvailability();
      const availableStock = currentStock !== null ? currentStock : event.availableTickets;
      
      if (availableStock < quantity) {
        setIsProcessing(false);
        setError(`❌ No hay suficientes entradas disponibles. Solo quedan ${availableStock} entrada(s). Por favor, ajusta la cantidad.`);
        setQuantity(Math.min(quantity, availableStock));
        return;
      }

      if (availableStock === 0) {
        setIsProcessing(false);
        setError('❌ Lo sentimos, este evento ya no tiene entradas disponibles.');
        return;
      }

      // Generar datos de compra
      const orderNumber = generateOrderNumber();
      const serviceCharge = quantity * 500;
      const totalPrice = event.price * quantity + serviceCharge;
      const purchaseDate = formatPurchaseDate();

      // Preparar datos para el email
      const purchaseDetails: PurchaseDetails = {
        orderNumber,
        event,
        quantity,
        totalPrice,
        serviceCharge,
        purchaseDate,
        user
      };

      // Procesar compra completa con SQLAlchemy
      console.log('🛒 Procesando compra con base de datos SQLAlchemy...');
      
      const purchaseResult = await processCompletePurchase(purchaseDetails);
      
      if (!purchaseResult.success) {
        throw new Error(purchaseResult.message);
      }

      console.log('✅ Compra procesada exitosamente:', purchaseResult.orderNumber);

      // Crear objeto purchase para compatibilidad con el frontend
      const purchase: Purchase = {
        id: purchaseResult.purchaseId?.toString() || `purchase_${Date.now()}`,
        orderNumber: purchaseResult.orderNumber || orderNumber,
        userId: user.id,
        eventId: event.id,
        quantity,
        unitPrice: event.price,
        serviceCharge,
        totalPrice,
        purchaseDate,
        status: 'completed',
        emailSent: true // Ya se envió en processCompletePurchase
      };

      // Simular proceso de pago exitoso
      setTimeout(() => {
        setIsProcessing(false);
        // Navegar a confirmación con datos de compra
        onNavigate('confirmation', eventId, purchase);
      }, 1500);

    } catch (error) {
      console.error('Error en el proceso de pago:', error);
      setIsProcessing(false);
      setEmailStatus({
        sent: false,
        error: 'Error en el proceso de pago'
      });
    }
  };

  return (
    <div className="min-h-screen bg-background py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <Button
          variant="ghost"
          onClick={() => onNavigate('event', eventId)}
          className="mb-6"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Volver al evento
        </Button>

        {/* Mostrar mensaje de error si existe */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
            {error}
          </div>
        )}

        {/* Mostrar advertencia de stock si existe */}
        {stockWarning && (
          <div className="bg-yellow-50 border border-yellow-200 text-yellow-700 px-4 py-3 rounded-md mb-6">
            {stockWarning}
          </div>
        )}

        {/* Mostrar cuando se está verificando stock */}
        {isCheckingStock && (
          <div className="bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded-md mb-6 flex items-center gap-2">
            <Loader2 className="w-4 h-4 animate-spin" />
            Verificando disponibilidad de entradas...
          </div>
        )}

        <h1 className="mb-8">Checkout</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Checkout Form */}
          <div className="lg:col-span-2 space-y-6">
            {/* User Info */}
            <div className="bg-card rounded-lg p-6 shadow-md">
              <h3 className="mb-4">Información del comprador</h3>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label>Nombre</Label>
                  <Input value={user?.name} disabled className="mt-1" />
                </div>
                <div>
                  <Label>Apellido</Label>
                  <Input value={user?.lastName} disabled className="mt-1" />
                </div>
                <div>
                  <Label>RUT</Label>
                  <Input value={user?.rut || ''} disabled className="mt-1" />
                </div>
                <div className="col-span-2">
                  <Label>Email</Label>
                  <Input value={user?.email} disabled className="mt-1" />
                </div>
              </div>
            </div>

            {/* Ticket Selection */}
            <div className="bg-card rounded-lg p-6 shadow-md">
              <div className="flex items-center justify-between mb-4">
                <h3 className="mb-0">Cantidad de entradas</h3>
                {event.availableTickets !== undefined && (
                  <span className={`text-sm font-medium ${
                    event.availableTickets < 5 
                      ? 'text-red-600' 
                      : event.availableTickets < 20 
                      ? 'text-yellow-600' 
                      : 'text-green-600'
                  }`}>
                    {event.availableTickets} disponibles
                  </span>
                )}
              </div>
              <div className="flex items-center gap-4">
                <Button
                  variant="outline"
                  size="icon"
                  onClick={handleDecreaseQuantity}
                  disabled={quantity <= 1}
                >
                  <Minus className="w-4 h-4" />
                </Button>
                <span className="text-2xl w-16 text-center">{quantity}</span>
                <Button
                  variant="outline"
                  size="icon"
                  onClick={handleIncreaseQuantity}
                  disabled={quantity >= event.availableTickets || quantity >= 10 || isCheckingStock}
                >
                  <Plus className="w-4 h-4" />
                </Button>
                <span className="text-muted-foreground ml-4">
                  Máximo 10 entradas por compra
                </span>
              </div>
              {event.availableTickets !== undefined && event.availableTickets < quantity && (
                <div className="mt-3 text-sm text-red-600">
                  ⚠️ Solo hay {event.availableTickets} entradas disponibles. Por favor, ajusta la cantidad.
                </div>
              )}
            </div>

            {/* Payment Method */}
            <div className="bg-card rounded-lg p-6 shadow-md">
              <h3 className="mb-4">Método de pago</h3>
              <div className="space-y-4">
                <div>
                  <Label htmlFor="card-number">Número de tarjeta</Label>
                  <Input
                    id="card-number"
                    placeholder="1234 5678 9012 3456"
                    className="mt-1"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="expiry">Fecha de expiración</Label>
                    <Input
                      id="expiry"
                      placeholder="MM/AA"
                      className="mt-1"
                    />
                  </div>
                  <div>
                    <Label htmlFor="cvv">CVV</Label>
                    <Input
                      id="cvv"
                      placeholder="123"
                      className="mt-1"
                    />
                  </div>
                </div>
                <div>
                  <Label htmlFor="card-name">Nombre en la tarjeta</Label>
                  <Input
                    id="card-name"
                    placeholder="Nombre completo"
                    className="mt-1"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="bg-card rounded-lg p-6 shadow-md sticky top-24">
              <h3 className="mb-4">Resumen de la compra</h3>
              
              <div className="mb-4">
                <img
                  src={event.image}
                  alt={event.title}
                  className="w-full h-32 object-cover rounded-lg"
                />
              </div>

              <div className="space-y-3 mb-6">
                <h4>{event.title}</h4>
                <p className="text-muted-foreground">{event.artist}</p>
                <p className="text-sm text-muted-foreground">{event.date}</p>
                <p className="text-sm text-muted-foreground">{event.venue}</p>
              </div>

              <div className="border-t border-border pt-4 space-y-2 mb-6">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Entradas ({quantity})</span>
                  <span>${(event.price * quantity).toLocaleString('es-CL')}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Cargo por servicio</span>
                  <span>${(quantity * 500).toLocaleString('es-CL')}</span>
                </div>
                <div className="border-t border-border pt-2 flex justify-between">
                  <span>Total</span>
                  <span className="text-xl text-primary">
                    ${(totalPrice + quantity * 500).toLocaleString('es-CL')}
                  </span>
                </div>
              </div>

              <Button
                className="w-full"
                size="lg"
                onClick={handlePayment}
                disabled={isProcessing || (event.availableTickets !== undefined && (event.availableTickets < quantity || event.availableTickets === 0))}
              >
                {isProcessing ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Procesando pago...
                  </>
                ) : (
                  <>
                    <CreditCard className="w-4 h-4 mr-2" />
                    Pagar ahora
                  </>
                )}
              </Button>
              
              {/* Mostrar estado del email si hay error */}
              {emailStatus.error && (
                <div className="mt-3 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                  <p className="text-sm text-yellow-800">
                    ⚠️ El pago se procesó correctamente, pero hubo un problema al enviar el email de confirmación. 
                    Recibirás la confirmación por email en breve.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
