SELECT OrderItem.ItemId, Item.Name, Item.Price, OrderItem.Quantity, Item.IsOnSale
FROM OrderItem
JOIN Item ON Item.Id = OrderItem.ItemId
JOIN [Order] ON [Order].Id = OrderItem.OrderId
WHERE [Order].Status = 1
