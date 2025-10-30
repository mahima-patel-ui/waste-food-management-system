-- Q1_Providers_Receivers_By_City
SELECT p.City AS City,
       COUNT(DISTINCT p.Provider_ID) AS providers,
       COUNT(DISTINCT r.Receiver_ID) AS receivers
FROM Providers p
LEFT JOIN Receivers r ON r.City = p.City
GROUP BY p.City
ORDER BY providers DESC, receivers DESC;

-- Q2_Top_Provider_Type_By_Quantity
SELECT Provider_Type,
       SUM(Quantity) AS total_quantity
FROM Food_Listings
GROUP BY Provider_Type
ORDER BY total_quantity DESC;

-- Q3_Provider_Contacts_By_City
SELECT Name, Type, Address, City, Contact
FROM Providers
WHERE City = :city
ORDER BY Name;

-- Q4_Top_Receivers_By_Claims
SELECT r.Receiver_ID, r.Name, r.Type, r.City,
       COUNT(c.Claim_ID) AS total_claims
FROM Receivers r
LEFT JOIN Claims c ON c.Receiver_ID = r.Receiver_ID
GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
ORDER BY total_claims DESC, r.Name;

-- Q5_Total_Quantity_Available
SELECT SUM(Quantity) AS total_quantity_available
FROM Food_Listings;

-- Q6_City_With_Most_Listings
SELECT Location AS City, COUNT(*) AS listings
FROM Food_Listings
GROUP BY Location
ORDER BY listings DESC;

-- Q7_Most_Common_Food_Types
SELECT Food_Type, COUNT(*) AS count_items, SUM(Quantity) AS total_qty
FROM Food_Listings
GROUP BY Food_Type
ORDER BY count_items DESC, total_qty DESC;

-- Q8_Claims_Per_Food_Item
SELECT f.Food_ID, f.Food_Name, COUNT(c.Claim_ID) AS claims_count
FROM Food_Listings f
LEFT JOIN Claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Food_ID, f.Food_Name
ORDER BY claims_count DESC, f.Food_Name;

-- Q9_Provider_With_Most_Successful_Claims
SELECT p.Provider_ID, p.Name, COUNT(c.Claim_ID) AS successful_claims
FROM Providers p
JOIN Food_Listings f ON f.Provider_ID = p.Provider_ID
JOIN Claims c ON c.Food_ID = f.Food_ID
WHERE c.Status = 'Completed'
GROUP BY p.Provider_ID, p.Name
ORDER BY successful_claims DESC;

-- Q10_Claims_Status_Percentage
WITH totals AS (
  SELECT COUNT(*) AS total FROM Claims
),
counts AS (
  SELECT Status, COUNT(*) AS cnt FROM Claims GROUP BY Status
)
SELECT c.Status,
       c.cnt AS count,
       ROUND(100.0 * c.cnt / t.total, 2) AS percentage
FROM counts c CROSS JOIN totals t
ORDER BY percentage DESC;

-- Q11_Avg_Quantity_Claimed_Per_Receiver
WITH claimed AS (
  SELECT c.Receiver_ID, SUM(f.Quantity) AS qty
  FROM Claims c
  JOIN Food_Listings f ON f.Food_ID = c.Food_ID
  WHERE c.Status = 'Completed'
  GROUP BY c.Receiver_ID
)
SELECT r.Receiver_ID, r.Name, IFNULL(cl.qty, 0) AS total_claimed_qty
FROM Receivers r
LEFT JOIN claimed cl ON cl.Receiver_ID = r.Receiver_ID
ORDER BY total_claimed_qty DESC, r.Name;

-- Q12_Most_Claimed_Meal_Type
SELECT f.Meal_Type,
       COUNT(c.Claim_ID) AS claims_count
FROM Food_Listings f
JOIN Claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Meal_Type
ORDER BY claims_count DESC;

-- Q13_Total_Food_Donated_By_Provider
SELECT p.Provider_ID, p.Name, SUM(f.Quantity) AS total_donated_qty
FROM Providers p
JOIN Food_Listings f ON f.Provider_ID = p.Provider_ID
GROUP BY p.Provider_ID, p.Name
ORDER BY total_donated_qty DESC;

-- Q14_Near_Expiry_Items
SELECT Food_ID, Food_Name, Quantity, Expiry_Date, Location
FROM Food_Listings
WHERE DATE(Expiry_Date) <= DATE('now','+2 days')
ORDER BY DATE(Expiry_Date);

-- Q15_Unclaimed_Listings
SELECT f.Food_ID, f.Food_Name, f.Location, f.Quantity
FROM Food_Listings f
LEFT JOIN Claims c ON c.Food_ID = f.Food_ID AND c.Status = 'Completed'
GROUP BY f.Food_ID, f.Food_Name, f.Location, f.Quantity
HAVING COUNT(c.Claim_ID) = 0
ORDER BY f.Quantity DESC;

-- Q16_Claim_Throughput_By_City
SELECT f.Location AS City,
       SUM(CASE WHEN c.Status='Completed' THEN 1 ELSE 0 END) AS completed,
       SUM(CASE WHEN c.Status='Pending' THEN 1 ELSE 0 END) AS pending,
       SUM(CASE WHEN c.Status='Cancelled' THEN 1 ELSE 0 END) AS cancelled
FROM Food_Listings f
LEFT JOIN Claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Location
ORDER BY completed DESC, pending DESC;