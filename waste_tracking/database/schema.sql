-- Waste Segregation and Recycling Tracking System
-- MySQL Database Schema

CREATE DATABASE IF NOT EXISTS waste_tracking;
USE waste_tracking;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    User_ID INT AUTO_INCREMENT PRIMARY KEY,
    User_Name VARCHAR(255) NOT NULL,
    Email VARCHAR(255) NOT NULL UNIQUE,
    Phone_Number VARCHAR(20),
    Address TEXT,
    Password VARCHAR(255) NOT NULL,
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Admin Table
CREATE TABLE IF NOT EXISTS admin (
    Admin_ID INT AUTO_INCREMENT PRIMARY KEY,
    Username VARCHAR(255) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL,
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Waste Records Table
CREATE TABLE IF NOT EXISTS waste_records (
    Waste_ID INT AUTO_INCREMENT PRIMARY KEY,
    User_ID INT NOT NULL,
    Waste_Type VARCHAR(255) NOT NULL,
    Waste_Category VARCHAR(255) NOT NULL,
    Quantity DECIMAL(10,2) NOT NULL,
    Unit VARCHAR(20) DEFAULT 'kg',
    Description TEXT,
    Date_Recorded TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (User_ID) REFERENCES users(User_ID) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Recycling Table
CREATE TABLE IF NOT EXISTS recycling (
    Recycling_ID INT AUTO_INCREMENT PRIMARY KEY,
    Waste_ID INT NOT NULL,
    Recycling_Status VARCHAR(50) DEFAULT 'Pending',
    Recycling_Date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Notes TEXT,
    FOREIGN KEY (Waste_ID) REFERENCES waste_records(Waste_ID) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Default Admin Insert
INSERT INTO admin (Username, Password) VALUES ('admin', 'admin123');

-- Sample Users for Testing (passwords should be hashed in production)
INSERT INTO users (User_Name, Email, Phone_Number, Address, Password) VALUES
('John Doe', 'john@example.com', '9876543210', '123 Main St, City', 'password123'),
('Jane Smith', 'jane@example.com', '9876543211', '456 Oak Ave, Town', 'password123'),
('Rahul Kumar', 'rahul@example.com', '9876543212', '789 Pine Rd, Village', 'password123');

-- Sample Waste Records
INSERT INTO waste_records (User_ID, Waste_Type, Waste_Category, Quantity, Unit, Description) VALUES
(1, 'Food Waste', 'Biodegradable', 2.5, 'kg', 'Kitchen food scraps'),
(1, 'Paper', 'Recyclable', 3.0, 'kg', 'Old newspapers and magazines'),
(2, 'Plastic Bottles', 'Plastic Waste', 1.5, 'kg', 'PET bottles from household'),
(2, 'Batteries', 'Electronic Waste', 0.5, 'kg', 'Used AA batteries'),
(3, 'Glass', 'Recyclable', 2.0, 'kg', 'Broken glass bottles'),
(3, 'Food Waste', 'Biodegradable', 4.0, 'kg', 'Garden compost waste'),
(1, 'E-Waste', 'Electronic Waste', 3.0, 'kg', 'Old computer parts'),
(2, 'Plastic Bags', 'Plastic Waste', 1.0, 'kg', 'Shopping bags'),
(3, 'Diapers', 'Non-Recyclable', 2.0, 'kg', 'Used baby diapers');

-- Sample Recycling Records
INSERT INTO recycling (Waste_ID, Recycling_Status, Notes) VALUES
(2, 'Completed', 'Recycled at local center'),
(3, 'Completed', 'Sent to plastic recycling plant'),
(5, 'In Progress', 'Awaiting processing'),
(7, 'Pending', 'Scheduled for pickup'),
(1, 'Completed', 'Composted successfully');
select *from waste_records;

