-- This file should contain all code required to create & seed database tables.

-- Drop tables (if exists) section:
-- Order matters as dropping parent table before child tables will make psql scream 
-- Child table w/ foreign keys depend on parent tables
-- Could use cascade for dependencies 
DROP TABLE IF EXISTS rating_interaction;
DROP TABLE IF EXISTS request_interaction;
DROP TABLE IF EXISTS exhibition;
DROP TABLE IF EXISTS rating;
DROP TABLE IF EXISTS request;
DROP TABLE IF EXISTS floor;
DROP TABLE IF EXISTS department;

-- Create table section:
CREATE TABLE department(
    department_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    department_name VARCHAR(100)
);

CREATE TABLE floor(
    floor_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    floor_name VARCHAR(100)
); 

CREATE TABLE exhibition(
    exhibition_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    exhibition_name VARCHAR(100),
    exhibition_description TEXT, 
    department_id SMALLINT,
    floor_id SMALLINT,
    exhibition_start_date DATE,
    FOREIGN KEY (department_id) REFERENCES department(department_id) ON DELETE SET NULL,
    FOREIGN KEY (floor_id) REFERENCES floor(floor_id) ON DELETE SET NULL
);

CREATE TABLE rating(
    rating_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    rating_value SMALLINT NOT NULL,
    rating_description VARCHAR(100)
);

CREATE TABLE request(
    request_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    request_value SMALLINT,
    request_description VARCHAR(100)
);

CREATE TABLE request_interaction(
    request_interaction_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    exhibition_id SMALLINT NOT NULL,
    request_id SMALLINT NOT NULL,
    event_at TIMESTAMP NOT NULL,
    FOREIGN KEY(exhibition_id) REFERENCES exhibition(exhibition_id) ON DELETE SET NULL,
    FOREIGN KEY(request_id) REFERENCES request(request_id) ON DELETE SET NULL
);

CREATE TABLE rating_interaction(
    rating_interaction_id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    exhibition_id SMALLINT NOT NULL,
    rating_id SMALLINT NOT NULL,
    event_at TIMESTAMP,
    FOREIGN KEY(exhibition_id) REFERENCES exhibition(exhibition_id) ON DELETE SET NULL,
    FOREIGN KEY(rating_id) REFERENCES rating(rating_id) ON DELETE SET NULL
);
