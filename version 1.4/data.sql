CREATE TABLE IF NOT EXISTS Users (
    UserID INTEGER PRIMARY KEY,
    uName  TEXT NOT NULL,
    fName  TEXT NOT NULL,
    lName  TEXT NOT NULL,
    pWord  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS EnegyUsage (
    EnID       INTEGER PRIMARY KEY,
    totalUsage INTEGER NOT NULL,
    lastDate   DATE CHECK(lastDate = strftime('%d/%m/%Y', lastdate)) NOT NULL,
    UserID     INTEGER NOT NULL,
    FOREIGN KEY (UserID) REFERENCES Users (UserID)
);

CREATE TABLE IF NOT EXISTS Purchases (
    PurID    INTEGER PRIMARY KEY,
    purDate  DATE NOT NULL,
    serTime  DATE,
    comments TEXT NOT NULL,
    UserID   INTEGER NOT NULL,
    ProdID   INTEGER,
    SerID    INTEGER,
    FOREIGN KEY (UserID) REFERENCES Users    (UserID),
    FOREIGN KEY (ProdID) REFERENCES Products (ProdID),
    FOREIGN KEY (SerID)  REFERENCES Services (SerID)
);  

CREATE TABLE IF NOT EXISTS Products (
    ProdID INTEGER PRIMARY KEY,
    sImage TEXT NOT NULL,
    lImage TEXT NOT NULL,
    price  REAL NOT NULL,
    bio    TEXT NOT NULL,
    stock  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS Services (
    SerID  INTEGER PRIMARY KEY,
    name   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS News (
    NewID   INTEGER PRIMARY KEY,
    image   TEXT NOT NULL,
    header  TEXT NOT NULL,
    content TEXT NOT NULL,
    date    DATE CHECK(date = strftime('%d/%m/%Y', date)) NOT NULL,
    src     TEXT NOT NULL
);