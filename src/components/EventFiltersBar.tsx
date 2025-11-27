import React from 'react';
import { Input } from './ui/input';
import { Label } from './ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from './ui/select';
import { Button } from './ui/button';
import { X } from 'lucide-react';

export interface FilterState {
  searchText: string;
  category: string;
  dateFrom: string;
  dateTo: string;
  priceRange: [number, number];
}

interface EventFiltersBarProps {
  filters: FilterState;
  onFiltersChange: (filters: FilterState) => void;
  categories: string[];
  minPrice: number;
  maxPrice: number;
}

export const EventFiltersBar: React.FC<EventFiltersBarProps> = ({
  filters,
  onFiltersChange,
  categories,
  minPrice,
  maxPrice,
}) => {
  const handleFilterChange = (key: keyof FilterState, value: any) => {
    onFiltersChange({
      ...filters,
      [key]: value,
    });
  };

  const clearFilters = () => {
    onFiltersChange({
      searchText: '',
      category: 'all',
      dateFrom: '',
      dateTo: '',
      priceRange: filters.priceRange, // Mantener el rango pero no usarlo en filtros
    });
  };

  const hasActiveFilters =
    filters.searchText !== '' ||
    filters.category !== 'all' ||
    filters.dateFrom !== '' ||
    filters.dateTo !== '';

  return (
    <div className="bg-card border-b border-border py-4 mb-6">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-end gap-4">
          {/* Búsqueda por texto */}
          <div className="flex-1 min-w-[200px]">
            <Label htmlFor="search" className="mb-2 block">Buscar eventos</Label>
            <Input
              id="search"
              type="text"
              placeholder="Buscar eventos..."
              value={filters.searchText}
              onChange={(e) => handleFilterChange('searchText', e.target.value)}
            />
          </div>

          {/* Filtro por categoría */}
          <div className="w-[180px]">
            <Label htmlFor="category" className="mb-2 block">Categoría</Label>
            <Select
              value={filters.category}
              onValueChange={(value) => handleFilterChange('category', value)}
            >
              <SelectTrigger id="category" className="bg-white">
                <SelectValue placeholder="Todas las categorías" />
              </SelectTrigger>
              <SelectContent className="bg-white">
                <SelectItem value="all">Todas las categorías</SelectItem>
                {categories.map((category) => (
                  <SelectItem key={category} value={category}>
                    {category}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Filtro por fecha desde */}
          <div className="w-[160px]">
            <Label htmlFor="dateFrom" className="mb-2 block">Fecha desde</Label>
            <Input
              id="dateFrom"
              type="date"
              value={filters.dateFrom}
              onChange={(e) => handleFilterChange('dateFrom', e.target.value)}
              placeholder="Desde"
            />
          </div>

          {/* Filtro por fecha hasta */}
          <div className="w-[160px]">
            <Label htmlFor="dateTo" className="mb-2 block">Fecha hasta</Label>
            <Input
              id="dateTo"
              type="date"
              value={filters.dateTo}
              onChange={(e) => handleFilterChange('dateTo', e.target.value)}
              min={filters.dateFrom}
              placeholder="Hasta"
            />
          </div>

          {/* Botón limpiar filtros */}
          {hasActiveFilters && (
            <Button
              variant="ghost"
              size="sm"
              onClick={clearFilters}
              className="whitespace-nowrap"
            >
              <X className="w-4 h-4 mr-1" />
              Limpiar
            </Button>
          )}
        </div>

      </div>
    </div>
  );
};

