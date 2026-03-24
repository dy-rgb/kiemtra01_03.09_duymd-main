-- Create databases for Laptop and Mobile services
CREATE DATABASE laptop_db ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C';
CREATE DATABASE mobile_db ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C';

\c laptop_db
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

\c mobile_db
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
