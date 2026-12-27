const TOTALS = {"questions": 2147, "both": 950, "onlyTuned": 344, "onlyBase": 124, "neither": 729};
const ANSWERS = [
 {
  "question": "Show the capital of the region that has the most buildings.",
  "db": "region_building",
  "gold": {
   "columns": [
    "Capital"
   ],
   "rows": [
    [
     "Genoa"
    ]
   ],
   "total": 1
  },
  "base": {
   "sql": "SELECT Capital FROM region ORDER BY Population DESC LIMIT 1",
   "correct": false,
   "columns": [
    "Capital"
   ],
   "rows": [
    [
     "Milan"
    ]
   ],
   "total": 1
  },
  "tuned": {
   "sql": "SELECT t1.Capital FROM region AS t1 JOIN building AS t2 ON t1.Region_ID = t2.Region_ID GROUP BY t1.Region_ID ORDER BY COUNT(*) DESC LIMIT 1",
   "correct": true,
   "columns": [
    "Capital"
   ],
   "rows": [
    [
     "Genoa"
    ]
   ],
   "total": 1
  }
 },
 {
  "question": "Show all client names and the number of orders each has made.",
  "db": "book_1",
  "gold": {
   "columns": [
    "Name",
    "count(*)"
   ],
   "rows": [
    [
     "James Smith",
     2
    ],
    [
     "Laura Jones",
     1
    ],
    [
     "Peter Doe",
     1
    ],
    [
     "Rose Johnson",
     1
    ],
    [
     "Joseph Clinton",
     1
    ]
   ],
   "total": 5
  },
  "base": {
   "sql": "SELECT Name, COUNT(*) FROM Client GROUP BY Name",
   "correct": false,
   "columns": [
    "Name",
    "COUNT(*)"
   ],
   "rows": [
    [
     "Betty Fraser",
     1
    ],
    [
     "James Smith",
     1
    ],
    [
     "Joseph Clinton",
     1
    ],
    [
     "Laura Jones",
     1
    ],
    [
     "Peter Doe",
     1
    ],
    [
     "Rose Johnson",
     1
    ]
   ],
   "total": 6
  },
  "tuned": {
   "sql": "SELECT T1.name , count(*) FROM client AS T1 JOIN orders AS T2 ON T1.idclient = T2.idclient GROUP BY T1.idclient",
   "correct": true,
   "columns": [
    "Name",
    "count(*)"
   ],
   "rows": [
    [
     "James Smith",
     2
    ],
    [
     "Laura Jones",
     1
    ],
    [
     "Peter Doe",
     1
    ],
    [
     "Rose Johnson",
     1
    ],
    [
     "Joseph Clinton",
     1
    ]
   ],
   "total": 5
  }
 },
 {
  "question": "Which country has the greatest number of official languages?",
  "db": "country_language",
  "gold": {
   "columns": [
    "name"
   ],
   "rows": [
    [
     "Switzerland"
    ]
   ],
   "total": 1
  },
  "base": {
   "sql": "SELECT T2.name FROM official_languages AS T1 JOIN countries AS T2 ON T1.country_id = T2.id ORDER BY count(*) DESC LIMIT 1",
   "correct": false,
   "error": "misuse of aggregate: count()"
  },
  "tuned": {
   "sql": "SELECT T2.name FROM official_languages AS T1 JOIN countries AS T2 ON T1.country_id = T2.id GROUP BY T1.country_id ORDER BY count(*) DESC LIMIT 1",
   "correct": true,
   "columns": [
    "name"
   ],
   "rows": [
    [
     "Switzerland"
    ]
   ],
   "total": 1
  }
 },
 {
  "question": "Find the book series that have some book selling more than 1000 and some book less 500.",
  "db": "book_press",
  "gold": {
   "columns": [
    "Book_Series"
   ],
   "rows": [
    [
     "LT"
    ],
    [
     "MM"
    ]
   ],
   "total": 2
  },
  "base": {
   "sql": "SELECT Book_Series FROM book WHERE Sale_Amount > 1000 OR Sale_Amount < 500",
   "correct": false,
   "columns": [
    "Book_Series"
   ],
   "rows": [
    [
     "LT"
    ],
    [
     "LT"
    ],
    [
     "MM"
    ],
    [
     "MM"
    ],
    [
     "LT"
    ],
    [
     "MM"
    ]
   ],
   "total": 10
  },
  "tuned": {
   "sql": "SELECT Book_Series FROM book WHERE Sale_Amount > 1000 INTERSECT SELECT Book_Series FROM book WHERE Sale_Amount < 500",
   "correct": true,
   "columns": [
    "Book_Series"
   ],
   "rows": [
    [
     "LT"
    ],
    [
     "MM"
    ]
   ],
   "total": 2
  }
 },
 {
  "question": "What are the names of clubs that do not have any players?",
  "db": "soccer_3",
  "gold": {
   "columns": [
    "Name"
   ],
   "rows": [
    [
     "Aston Villa"
    ],
    [
     "Bolton Wanderers"
    ],
    [
     "Hull City"
    ],
    [
     "Liverpool"
    ]
   ],
   "total": 4
  },
  "base": {
   "sql": "SELECT Name FROM club WHERE Club_ID NOT IN (SELECT Club_ID FROM player)",
   "correct": true,
   "columns": [
    "Name"
   ],
   "rows": [
    [
     "Aston Villa"
    ],
    [
     "Bolton Wanderers"
    ],
    [
     "Hull City"
    ],
    [
     "Liverpool"
    ]
   ],
   "total": 4
  },
  "tuned": {
   "sql": "SELECT name FROM club WHERE club_id NOT IN (SELECT club_id FROM player)",
   "correct": true,
   "columns": [
    "Name"
   ],
   "rows": [
    [
     "Aston Villa"
    ],
    [
     "Bolton Wanderers"
    ],
    [
     "Hull City"
    ],
    [
     "Liverpool"
    ]
   ],
   "total": 4
  }
 },
 {
  "question": "Show all product names with price higher than the average.",
  "db": "customers_and_orders",
  "gold": {
   "columns": [
    "product_name"
   ],
   "rows": [
    [
     "Yellow Jeans"
    ],
    [
     "Mouse"
    ],
    [
     "Drive"
    ],
    [
     "Black Topping"
    ]
   ],
   "total": 4
  },
  "base": {
   "sql": "SELECT product_name FROM Products WHERE product_price > (SELECT AVG(product_price) FROM Products)",
   "correct": true,
   "columns": [
    "product_name"
   ],
   "rows": [
    [
     "Yellow Jeans"
    ],
    [
     "Mouse"
    ],
    [
     "Drive"
    ],
    [
     "Black Topping"
    ]
   ],
   "total": 4
  },
  "tuned": {
   "sql": "SELECT product_name FROM products WHERE product_price > (SELECT avg(product_price) FROM products)",
   "correct": true,
   "columns": [
    "product_name"
   ],
   "rows": [
    [
     "Yellow Jeans"
    ],
    [
     "Mouse"
    ],
    [
     "Drive"
    ],
    [
     "Black Topping"
    ]
   ],
   "total": 4
  }
 },
 {
  "question": "What is the name of the city furthest to Boston?",
  "db": "address_1",
  "gold": {
   "columns": [
    "city_name"
   ],
   "rows": [
    [
     "Paris"
    ]
   ],
   "total": 1
  },
  "base": {
   "sql": "SELECT T1.city_name FROM City AS T1 JOIN Direct_distance AS T2 ON T1.city_code = T2.city1_code WHERE T2.city_name = 'Boston' ORDER BY T2.distance DESC LIMIT 1",
   "correct": false,
   "error": "no such column: T2.city_name"
  },
  "tuned": {
   "sql": "SELECT city_name FROM city WHERE city_code IN ( SELECT city2_code FROM direct_distance WHERE city1_code = \"BOSTON\" ) ORDER BY distance DESC LIMIT 1",
   "correct": false,
   "error": "no such column: distance"
  }
 },
 {
  "question": "Select the warehouse codes along with the number of boxes in each warehouse.",
  "db": "warehouse_1",
  "gold": {
   "columns": [
    "Warehouse",
    "count(*)"
   ],
   "rows": [
    [
     1,
     4
    ],
    [
     2,
     2
    ],
    [
     3,
     2
    ],
    [
     4,
     2
    ],
    [
     5,
     1
    ]
   ],
   "total": 5
  },
  "base": {
   "sql": "SELECT Warehouse, COUNT(*) FROM Boxes GROUP BY Warehouse",
   "correct": true,
   "columns": [
    "Warehouse",
    "COUNT(*)"
   ],
   "rows": [
    [
     1,
     4
    ],
    [
     2,
     2
    ],
    [
     3,
     2
    ],
    [
     4,
     2
    ],
    [
     5,
     1
    ]
   ],
   "total": 5
  },
  "tuned": {
   "sql": "SELECT T2.Warehouse , count(*) FROM Boxes AS T1 JOIN Warehouses AS T2 ON T1.Warehouse = T2.Code GROUP BY T1.Warehouse",
   "correct": false,
   "error": "no such column: T2.Warehouse"
  }
 }
];
