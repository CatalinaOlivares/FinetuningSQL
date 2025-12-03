-- =============================================
-- TechStore Seed Data
-- Datos de prueba para el proyecto de Fine-tuning
-- =============================================

-- Insertar categorías (8 categorías)
INSERT INTO categories (name, description) VALUES
('Smartphones', 'Teléfonos inteligentes y accesorios'),
('Laptops', 'Computadoras portátiles'),
('Tablets', 'Tabletas electrónicas'),
('Audio', 'Audífonos, parlantes y equipos de sonido'),
('Gaming', 'Consolas y accesorios para videojuegos'),
('Wearables', 'Relojes inteligentes y dispositivos vestibles'),
('Accesorios', 'Cables, cargadores y fundas'),
('Monitores', 'Pantallas y monitores para computadora');

-- Insertar productos (42 productos)
INSERT INTO products (name, description, price, category_id, stock, sku) VALUES
-- Smartphones (10 productos)
('iPhone 15 Pro Max', 'Apple iPhone 15 Pro Max 256GB', 1199.99, 1, 25, 'IPHONE15PM-256'),
('iPhone 15', 'Apple iPhone 15 128GB', 799.99, 1, 40, 'IPHONE15-128'),
('Samsung Galaxy S24 Ultra', 'Samsung Galaxy S24 Ultra 512GB', 1299.99, 1, 20, 'SGS24U-512'),
('Samsung Galaxy S24', 'Samsung Galaxy S24 256GB', 899.99, 1, 35, 'SGS24-256'),
('Google Pixel 8 Pro', 'Google Pixel 8 Pro 256GB', 999.99, 1, 15, 'PIXEL8P-256'),
('Google Pixel 8', 'Google Pixel 8 128GB', 699.99, 1, 30, 'PIXEL8-128'),
('OnePlus 12', 'OnePlus 12 256GB', 799.99, 1, 18, 'OP12-256'),
('Xiaomi 14 Pro', 'Xiaomi 14 Pro 512GB', 899.99, 1, 22, 'XI14P-512'),
('Motorola Edge 40', 'Motorola Edge 40 256GB', 549.99, 1, 28, 'MOTE40-256'),
('Nothing Phone 2', 'Nothing Phone 2 256GB', 599.99, 1, 12, 'NP2-256'),

-- Laptops (8 productos)
('MacBook Pro 14"', 'Apple MacBook Pro 14 pulgadas M3 Pro', 1999.99, 2, 15, 'MBP14-M3P'),
('MacBook Air 15"', 'Apple MacBook Air 15 pulgadas M3', 1299.99, 2, 25, 'MBA15-M3'),
('Dell XPS 15', 'Dell XPS 15 Intel Core i7 32GB RAM', 1799.99, 2, 10, 'DXPS15-I7'),
('HP Spectre x360', 'HP Spectre x360 14" Intel Core i7', 1499.99, 2, 12, 'HPSX360-14'),
('Lenovo ThinkPad X1', 'Lenovo ThinkPad X1 Carbon Gen 11', 1699.99, 2, 8, 'LTPX1-G11'),
('ASUS ROG Zephyrus', 'ASUS ROG Zephyrus G16 Gaming', 2199.99, 2, 6, 'AROGZ-G16'),
('Acer Swift Go 14', 'Acer Swift Go 14 Intel Core i5', 799.99, 2, 20, 'ASWG14-I5'),
('Microsoft Surface Laptop', 'Microsoft Surface Laptop 5 13.5"', 1299.99, 2, 14, 'MSSL5-13'),

-- Tablets (6 productos)
('iPad Pro 12.9"', 'Apple iPad Pro 12.9 pulgadas M2 256GB', 1099.99, 3, 18, 'IPADP129-256'),
('iPad Air', 'Apple iPad Air 10.9 pulgadas M1 256GB', 749.99, 3, 30, 'IPADA-256'),
('Samsung Galaxy Tab S9', 'Samsung Galaxy Tab S9 Ultra 256GB', 1199.99, 3, 12, 'SGTS9U-256'),
('Microsoft Surface Pro 9', 'Microsoft Surface Pro 9 Intel i7', 1599.99, 3, 8, 'MSSP9-I7'),
('Lenovo Tab P12 Pro', 'Lenovo Tab P12 Pro 256GB', 699.99, 3, 15, 'LTP12P-256'),
('Amazon Fire HD 10', 'Amazon Fire HD 10 2023 32GB', 149.99, 3, 50, 'AFHD10-32'),

-- Audio (6 productos)
('AirPods Pro 2', 'Apple AirPods Pro 2da generación', 249.99, 4, 45, 'APP2'),
('Sony WH-1000XM5', 'Sony WH-1000XM5 Noise Cancelling', 349.99, 4, 25, 'SWHMX5'),
('Bose QuietComfort Ultra', 'Bose QuietComfort Ultra Headphones', 429.99, 4, 15, 'BQCU'),
('Samsung Galaxy Buds2 Pro', 'Samsung Galaxy Buds2 Pro', 199.99, 4, 35, 'SGB2P'),
('JBL Flip 6', 'JBL Flip 6 Portable Speaker', 129.99, 4, 40, 'JBLF6'),
('Sonos One', 'Sonos One Smart Speaker', 219.99, 4, 20, 'SONOS1'),

-- Gaming (6 productos)
('PlayStation 5', 'Sony PlayStation 5 Console', 499.99, 5, 10, 'PS5'),
('Xbox Series X', 'Microsoft Xbox Series X', 499.99, 5, 12, 'XBSX'),
('Nintendo Switch OLED', 'Nintendo Switch OLED Model', 349.99, 5, 25, 'NSWOLED'),
('PS5 DualSense Controller', 'PlayStation 5 DualSense Wireless', 69.99, 5, 60, 'PS5DS'),
('Xbox Elite Controller', 'Xbox Elite Wireless Controller Series 2', 179.99, 5, 20, 'XBEC2'),
('Steam Deck 512GB', 'Valve Steam Deck 512GB', 549.99, 5, 8, 'STDK512'),

-- Wearables (4 productos)
('Apple Watch Ultra 2', 'Apple Watch Ultra 2 49mm', 799.99, 6, 15, 'AWU2-49'),
('Apple Watch Series 9', 'Apple Watch Series 9 45mm', 429.99, 6, 30, 'AWS9-45'),
('Samsung Galaxy Watch 6', 'Samsung Galaxy Watch 6 Classic', 399.99, 6, 22, 'SGW6C'),
('Garmin Fenix 7', 'Garmin Fenix 7 Pro Solar', 899.99, 6, 10, 'GF7PS'),

-- Accesorios (2 productos)
('Apple MagSafe Charger', 'Cargador MagSafe para iPhone', 39.99, 7, 100, 'AMSC'),
('Anker PowerCore 26800', 'Batería externa 26800mAh', 65.99, 7, 50, 'APC26800');

-- Insertar clientes (50 clientes de diferentes países)
INSERT INTO customers (name, email, phone, country, city, address) VALUES
-- Chile (15 clientes)
('Juan Pérez', 'juan.perez@email.cl', '+56912345678', 'Chile', 'Santiago', 'Av. Providencia 1234'),
('María González', 'maria.gonzalez@email.cl', '+56923456789', 'Chile', 'Santiago', 'Los Leones 567'),
('Carlos Rodríguez', 'carlos.rodriguez@email.cl', '+56934567890', 'Chile', 'Valparaíso', 'Av. Brasil 890'),
('Ana Martínez', 'ana.martinez@email.cl', '+56945678901', 'Chile', 'Concepción', 'O''Higgins 123'),
('Pedro Silva', 'pedro.silva@email.cl', '+56956789012', 'Chile', 'Santiago', 'Apoquindo 4500'),
('Laura Díaz', 'laura.diaz@email.cl', '+56967890123', 'Chile', 'Viña del Mar', 'Av. Libertad 789'),
('Diego Muñoz', 'diego.munoz@email.cl', '+56978901234', 'Chile', 'Santiago', 'Las Condes 2345'),
('Camila Rojas', 'camila.rojas@email.cl', '+56989012345', 'Chile', 'Antofagasta', 'Av. Angamos 456'),
('Francisco López', 'francisco.lopez@email.cl', '+56990123456', 'Chile', 'Temuco', 'Av. Alemania 789'),
('Valentina Castro', 'valentina.castro@email.cl', '+56901234567', 'Chile', 'Santiago', 'Vitacura 1234'),
('Sebastián Fernández', 'sebastian.fernandez@email.cl', '+56911111111', 'Chile', 'Rancagua', 'Estado 567'),
('Javiera Morales', 'javiera.morales@email.cl', '+56922222222', 'Chile', 'Santiago', 'Ñuñoa 890'),
('Nicolás Herrera', 'nicolas.herrera@email.cl', '+56933333333', 'Chile', 'Puerto Montt', 'Av. Diego Portales 123'),
('Isidora Vargas', 'isidora.vargas@email.cl', '+56944444444', 'Chile', 'La Serena', 'Francisco de Aguirre 456'),
('Matías Soto', 'matias.soto@email.cl', '+56955555555', 'Chile', 'Santiago', 'El Bosque 789'),

-- Argentina (10 clientes)
('Luciana García', 'luciana.garcia@email.ar', '+5491123456789', 'Argentina', 'Buenos Aires', 'Av. Corrientes 1234'),
('Martín Romero', 'martin.romero@email.ar', '+5491134567890', 'Argentina', 'Buenos Aires', 'Palermo 567'),
('Sofía Álvarez', 'sofia.alvarez@email.ar', '+5491145678901', 'Argentina', 'Córdoba', 'Av. Colón 890'),
('Lucas Fernández', 'lucas.fernandez@email.ar', '+5491156789012', 'Argentina', 'Rosario', 'San Martín 123'),
('Catalina Ruiz', 'catalina.ruiz@email.ar', '+5491167890123', 'Argentina', 'Mendoza', 'Las Heras 456'),
('Tomás Gómez', 'tomas.gomez@email.ar', '+5491178901234', 'Argentina', 'Buenos Aires', 'Recoleta 789'),
('Valentina López', 'valentina.lopez@email.ar', '+5491189012345', 'Argentina', 'La Plata', 'Calle 7 1234'),
('Joaquín Torres', 'joaquin.torres@email.ar', '+5491190123456', 'Argentina', 'Mar del Plata', 'Av. Luro 567'),
('Emma Sánchez', 'emma.sanchez@email.ar', '+5491101234567', 'Argentina', 'Buenos Aires', 'Belgrano 890'),
('Benjamín Díaz', 'benjamin.diaz@email.ar', '+5491112345678', 'Argentina', 'Tucumán', 'San Lorenzo 123'),

-- México (10 clientes)
('Alejandra Hernández', 'alejandra.hernandez@email.mx', '+5215512345678', 'México', 'Ciudad de México', 'Av. Reforma 1234'),
('José Luis Ramírez', 'joseluis.ramirez@email.mx', '+5215523456789', 'México', 'Guadalajara', 'Av. Chapultepec 567'),
('Fernanda Torres', 'fernanda.torres@email.mx', '+5215534567890', 'México', 'Monterrey', 'Av. Constitución 890'),
('Ricardo Morales', 'ricardo.morales@email.mx', '+5215545678901', 'México', 'Ciudad de México', 'Polanco 123'),
('Paola Jiménez', 'paola.jimenez@email.mx', '+5215556789012', 'México', 'Puebla', 'Av. Juárez 456'),
('Daniel Cruz', 'daniel.cruz@email.mx', '+5215567890123', 'México', 'Cancún', 'Av. Tulum 789'),
('Mariana Flores', 'mariana.flores@email.mx', '+5215578901234', 'México', 'Ciudad de México', 'Coyoacán 1234'),
('Gabriel Mendoza', 'gabriel.mendoza@email.mx', '+5215589012345', 'México', 'Tijuana', 'Av. Revolución 567'),
('Andrea Ortiz', 'andrea.ortiz@email.mx', '+5215590123456', 'México', 'Querétaro', 'Centro Histórico 890'),
('Miguel Vega', 'miguel.vega@email.mx', '+5215501234567', 'México', 'León', 'Blvd. López Mateos 123'),

-- España (8 clientes)
('Carmen Martín', 'carmen.martin@email.es', '+34612345678', 'España', 'Madrid', 'Gran Vía 1234'),
('Pablo García', 'pablo.garcia@email.es', '+34623456789', 'España', 'Barcelona', 'Las Ramblas 567'),
('Elena Rodríguez', 'elena.rodriguez@email.es', '+34634567890', 'España', 'Valencia', 'Av. Blasco Ibáñez 890'),
('Javier López', 'javier.lopez@email.es', '+34645678901', 'España', 'Sevilla', 'Av. de la Constitución 123'),
('Laura Sánchez', 'laura.sanchez@email.es', '+34656789012', 'España', 'Bilbao', 'Gran Vía 456'),
('David Fernández', 'david.fernandez@email.es', '+34667890123', 'España', 'Madrid', 'Salamanca 789'),
('Marta González', 'marta.gonzalez@email.es', '+34678901234', 'España', 'Málaga', 'Calle Larios 1234'),
('Sergio Pérez', 'sergio.perez@email.es', '+34689012345', 'España', 'Zaragoza', 'Paseo Independencia 567'),

-- Colombia (7 clientes)
('Camilo Vargas', 'camilo.vargas@email.co', '+5731123456789', 'Colombia', 'Bogotá', 'Carrera 7 1234'),
('Daniela Castro', 'daniela.castro@email.co', '+5731234567890', 'Colombia', 'Medellín', 'El Poblado 567'),
('Santiago Moreno', 'santiago.moreno@email.co', '+5731345678901', 'Colombia', 'Cali', 'Av. Sexta 890'),
('Valeria Herrera', 'valeria.herrera@email.co', '+5731456789012', 'Colombia', 'Barranquilla', 'Carrera 53 123'),
('Andrés Jiménez', 'andres.jimenez@email.co', '+5731567890123', 'Colombia', 'Bogotá', 'Usaquén 456'),
('Isabella Rojas', 'isabella.rojas@email.co', '+5731678901234', 'Colombia', 'Cartagena', 'Centro Histórico 789'),
('Felipe Muñoz', 'felipe.munoz@email.co', '+5731789012345', 'Colombia', 'Bogotá', 'Chapinero 1234');

-- Insertar órdenes (100+ órdenes distribuidas en los últimos 6 meses)
INSERT INTO orders (customer_id, product_id, quantity, unit_price, total, status, created_at) VALUES
-- Enero 2024
(1, 1, 1, 1199.99, 1199.99, 'delivered', '2024-01-05 10:30:00'),
(2, 27, 2, 249.99, 499.98, 'delivered', '2024-01-07 14:15:00'),
(3, 11, 1, 1999.99, 1999.99, 'delivered', '2024-01-10 09:45:00'),
(16, 33, 1, 499.99, 499.99, 'delivered', '2024-01-12 16:20:00'),
(26, 3, 1, 1299.99, 1299.99, 'delivered', '2024-01-15 11:00:00'),
(36, 19, 1, 1099.99, 1099.99, 'delivered', '2024-01-18 13:30:00'),
(43, 28, 1, 349.99, 349.99, 'delivered', '2024-01-20 15:45:00'),
(5, 37, 1, 799.99, 799.99, 'delivered', '2024-01-22 10:00:00'),
(8, 41, 2, 39.99, 79.98, 'delivered', '2024-01-25 12:30:00'),
(12, 5, 1, 999.99, 999.99, 'delivered', '2024-01-28 14:00:00'),

-- Febrero 2024
(17, 12, 1, 1299.99, 1299.99, 'delivered', '2024-02-02 09:30:00'),
(22, 35, 1, 349.99, 349.99, 'delivered', '2024-02-05 11:15:00'),
(27, 29, 1, 429.99, 429.99, 'delivered', '2024-02-08 14:45:00'),
(32, 2, 1, 799.99, 799.99, 'delivered', '2024-02-10 16:00:00'),
(37, 36, 2, 69.99, 139.98, 'delivered', '2024-02-12 10:30:00'),
(42, 7, 1, 799.99, 799.99, 'delivered', '2024-02-15 13:00:00'),
(47, 13, 1, 1799.99, 1799.99, 'delivered', '2024-02-18 15:30:00'),
(4, 30, 1, 199.99, 199.99, 'delivered', '2024-02-20 09:00:00'),
(9, 20, 1, 749.99, 749.99, 'delivered', '2024-02-23 11:45:00'),
(14, 38, 1, 429.99, 429.99, 'delivered', '2024-02-26 14:15:00'),

-- Marzo 2024
(19, 4, 1, 899.99, 899.99, 'delivered', '2024-03-01 10:00:00'),
(24, 14, 1, 1499.99, 1499.99, 'delivered', '2024-03-04 12:30:00'),
(29, 21, 1, 1199.99, 1199.99, 'delivered', '2024-03-07 15:00:00'),
(34, 31, 2, 129.99, 259.98, 'delivered', '2024-03-10 09:45:00'),
(39, 6, 1, 699.99, 699.99, 'delivered', '2024-03-13 11:30:00'),
(44, 15, 1, 1699.99, 1699.99, 'delivered', '2024-03-16 14:00:00'),
(49, 34, 1, 499.99, 499.99, 'delivered', '2024-03-19 16:30:00'),
(6, 8, 1, 899.99, 899.99, 'delivered', '2024-03-22 10:15:00'),
(11, 22, 1, 1599.99, 1599.99, 'delivered', '2024-03-25 13:45:00'),
(15, 39, 1, 399.99, 399.99, 'delivered', '2024-03-28 15:30:00'),

-- Abril 2024
(20, 1, 1, 1199.99, 1199.99, 'delivered', '2024-04-01 09:00:00'),
(25, 16, 1, 2199.99, 2199.99, 'delivered', '2024-04-04 11:30:00'),
(30, 27, 1, 249.99, 249.99, 'delivered', '2024-04-07 14:00:00'),
(35, 9, 1, 549.99, 549.99, 'delivered', '2024-04-10 16:15:00'),
(40, 23, 1, 699.99, 699.99, 'delivered', '2024-04-13 10:45:00'),
(45, 32, 1, 219.99, 219.99, 'delivered', '2024-04-16 13:00:00'),
(50, 10, 1, 599.99, 599.99, 'delivered', '2024-04-19 15:30:00'),
(7, 40, 1, 899.99, 899.99, 'delivered', '2024-04-22 09:30:00'),
(13, 17, 1, 799.99, 799.99, 'delivered', '2024-04-25 12:00:00'),
(18, 24, 1, 149.99, 149.99, 'delivered', '2024-04-28 14:30:00'),

-- Mayo 2024
(23, 3, 1, 1299.99, 1299.99, 'delivered', '2024-05-01 10:00:00'),
(28, 11, 1, 1999.99, 1999.99, 'delivered', '2024-05-04 12:45:00'),
(33, 28, 1, 349.99, 349.99, 'delivered', '2024-05-07 15:15:00'),
(38, 33, 1, 499.99, 499.99, 'delivered', '2024-05-10 09:30:00'),
(43, 5, 1, 999.99, 999.99, 'delivered', '2024-05-13 11:45:00'),
(48, 19, 1, 1099.99, 1099.99, 'delivered', '2024-05-16 14:00:00'),
(2, 37, 1, 799.99, 799.99, 'delivered', '2024-05-19 16:30:00'),
(10, 41, 3, 39.99, 119.97, 'delivered', '2024-05-22 10:15:00'),
(16, 12, 1, 1299.99, 1299.99, 'delivered', '2024-05-25 13:00:00'),
(21, 29, 1, 429.99, 429.99, 'delivered', '2024-05-28 15:45:00'),

-- Junio 2024
(26, 2, 1, 799.99, 799.99, 'shipped', '2024-06-01 09:00:00'),
(31, 35, 1, 349.99, 349.99, 'shipped', '2024-06-03 11:30:00'),
(36, 7, 1, 799.99, 799.99, 'shipped', '2024-06-05 14:00:00'),
(41, 14, 1, 1499.99, 1499.99, 'shipped', '2024-06-07 16:30:00'),
(46, 20, 1, 749.99, 749.99, 'shipped', '2024-06-09 10:15:00'),
(1, 30, 2, 199.99, 399.98, 'shipped', '2024-06-11 12:45:00'),
(8, 36, 1, 69.99, 69.99, 'confirmed', '2024-06-13 15:00:00'),
(14, 4, 1, 899.99, 899.99, 'confirmed', '2024-06-15 09:30:00'),
(19, 21, 1, 1199.99, 1199.99, 'confirmed', '2024-06-17 11:45:00'),
(24, 6, 1, 699.99, 699.99, 'confirmed', '2024-06-19 14:15:00'),
(29, 13, 1, 1799.99, 1799.99, 'confirmed', '2024-06-21 16:00:00'),
(34, 27, 2, 249.99, 499.98, 'pending', '2024-06-23 10:30:00'),
(39, 1, 1, 1199.99, 1199.99, 'pending', '2024-06-25 13:00:00'),
(44, 38, 1, 429.99, 429.99, 'pending', '2024-06-27 15:30:00'),
(49, 33, 1, 499.99, 499.99, 'pending', '2024-06-29 09:00:00'),

-- Órdenes adicionales para más variedad
(3, 42, 1, 65.99, 65.99, 'delivered', '2024-02-14 10:00:00'),
(5, 25, 1, 1099.99, 1099.99, 'delivered', '2024-03-05 14:30:00'),
(7, 26, 1, 749.99, 749.99, 'delivered', '2024-04-08 11:15:00'),
(9, 18, 1, 1299.99, 1299.99, 'delivered', '2024-05-02 16:45:00'),
(11, 34, 1, 499.99, 499.99, 'delivered', '2024-01-30 09:30:00'),
(13, 40, 1, 899.99, 899.99, 'delivered', '2024-02-28 12:00:00'),
(15, 31, 1, 129.99, 129.99, 'delivered', '2024-03-15 15:00:00'),
(17, 32, 1, 219.99, 219.99, 'delivered', '2024-04-20 10:30:00'),
(19, 37, 1, 799.99, 799.99, 'delivered', '2024-05-08 13:45:00'),
(21, 39, 1, 399.99, 399.99, 'shipped', '2024-06-05 16:00:00'),

-- Más órdenes para llegar a 100+
(23, 41, 2, 39.99, 79.98, 'delivered', '2024-01-14 11:30:00'),
(25, 42, 1, 65.99, 65.99, 'delivered', '2024-02-07 14:45:00'),
(27, 1, 1, 1199.99, 1199.99, 'delivered', '2024-03-12 09:15:00'),
(29, 2, 1, 799.99, 799.99, 'delivered', '2024-04-05 12:30:00'),
(31, 3, 1, 1299.99, 1299.99, 'delivered', '2024-05-14 15:45:00'),
(33, 4, 1, 899.99, 899.99, 'shipped', '2024-06-08 10:00:00'),
(35, 5, 1, 999.99, 999.99, 'delivered', '2024-01-22 13:30:00'),
(37, 6, 1, 699.99, 699.99, 'delivered', '2024-02-16 16:15:00'),
(39, 7, 1, 799.99, 799.99, 'delivered', '2024-03-20 09:45:00'),
(41, 8, 1, 899.99, 899.99, 'delivered', '2024-04-14 12:00:00'),
(43, 9, 1, 549.99, 549.99, 'delivered', '2024-05-18 14:30:00'),
(45, 10, 1, 599.99, 599.99, 'shipped', '2024-06-12 11:00:00'),
(47, 11, 1, 1999.99, 1999.99, 'delivered', '2024-01-28 15:30:00'),
(49, 12, 1, 1299.99, 1299.99, 'delivered', '2024-02-22 10:15:00'),
(2, 13, 1, 1799.99, 1799.99, 'delivered', '2024-03-26 13:00:00'),
(4, 14, 1, 1499.99, 1499.99, 'delivered', '2024-04-30 16:00:00'),
(6, 15, 1, 1699.99, 1699.99, 'delivered', '2024-05-24 09:00:00'),
(8, 16, 1, 2199.99, 2199.99, 'confirmed', '2024-06-18 12:30:00'),
(10, 17, 1, 799.99, 799.99, 'delivered', '2024-01-08 14:45:00'),
(12, 18, 1, 1299.99, 1299.99, 'delivered', '2024-02-12 11:30:00'),

-- Órdenes canceladas para variedad
(40, 11, 1, 1999.99, 1999.99, 'cancelled', '2024-03-08 10:00:00'),
(42, 3, 1, 1299.99, 1299.99, 'cancelled', '2024-04-12 14:00:00'),
(44, 16, 1, 2199.99, 2199.99, 'cancelled', '2024-05-06 16:30:00');
