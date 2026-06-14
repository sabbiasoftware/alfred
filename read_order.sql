SELECT OrderItem.ItemId, Item.Name, Item.Price, OrderItem.Quantity, Item.IsOnSale
FROM OrderItem
JOIN Item ON Item.Id = OrderItem.ItemId
WHERE OrderId = 4
