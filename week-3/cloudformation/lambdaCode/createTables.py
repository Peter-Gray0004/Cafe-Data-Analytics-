
table_sql = '''-- Creates the location table
CREATE TABLE location (
    -- Adds fields to the table
    locationGUID varchar(6) NOT NULL,
    locationName varchar(255) NOT NULL,

    -- Defines primary key
    PRIMARY KEY (locationGUID)
);

-- Creates the orders table
CREATE TABLE orders (
    -- Adds fields to the table
    orderGUID varchar(255) NOT NULL,
    locationKey varchar(6) NOT NULL,
    orderTotal real NOT NULL,
    orderTime timestamp NOT NULL,
    payMethod varchar(5) NOT NULL,

    -- Defines primary & foreign key
    PRIMARY KEY (orderGUID),
    FOREIGN KEY (locationKey) REFERENCES location(locationGUID)
);


-- Creates the products table
CREATE TABLE products (
    -- Adds fields to the table
    productGUID varchar(255) NOT NULL,
    locationKey varchar(6) NOT NULL,
    productName varchar(255) NOT NULL,
    productPrice real NOT NULL,
    
    -- Defines primary & foreign key
    FOREIGN KEY (locationKey) REFERENCES location(locationGUID),
    PRIMARY KEY(productGUID)  
);

-- Creates the order contents table
CREATE TABLE orderContent (
    -- Adds fields to the table
    orderGUID varchar(255) NOT NULL,
    orderProduct varchar(255) NOT NULL,

    -- Defines primary & foreign key
    PRIMARY KEY (orderGUID, orderProduct),
    FOREIGN KEY (orderGUID) REFERENCES orders (orderGUID),
    FOREIGN KEY (orderProduct) REFERENCES products (productGUID)
);
'''