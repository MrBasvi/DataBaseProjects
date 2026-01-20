// Query 3: Delivery Pricing Calculation
Parse.Cloud.define('query3_deliveryPricing', async (request) => {
  const useMasterKey = { useMasterKey: true };
  const sevenDaysAgo = new Date();
  sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);

  // Get orders from last 7 days
  const orders = await new Parse.Query('Order')
    .greaterThanOrEqualTo('createdAt', sevenDaysAgo)
    .descending('createdAt')
    .include('senderWarehouse')
    .limit(1000)
    .find(useMasterKey);

  const orderIds = orders.map(o => o.id);

  // Get order items
  let itemsMap = new Map();
  if (orderIds.length) {
    const items = await new Parse.Query('OrderItem')
      .containedIn('order', orderIds.map(id => ({ __type: 'Pointer', className: 'Order', objectId: id })))
      .include('product')
      .limit(10000)
      .find(useMasterKey);

    for (const item of items) {
      const orderId = item.get('order').id;
      if (!itemsMap.has(orderId)) itemsMap.set(orderId, []);
      itemsMap.get(orderId).push(item);
    }
  }

  // Process each order
  const results = [];
  for (const order of orders) {
    const items = itemsMap.get(order.id) || [];
    let totalWeight = 0;
    let totalItems = 0;

    for (const item of items) {
      const quantity = item.get('quantity') || 0;
      totalItems += quantity;  // Учитываем quantity, а не просто +1
      const product = item.get('product');
      if (product) {
        totalWeight += (product.get('weightKg') || 0) * quantity;
      }
    }

    // Get pricing
    const warehouse = order.get('senderWarehouse');
    const city = order.get('deliveryCity');
    let basePrice = 0;
    let pricePerKg = 0;
    let urgencyMultiplier = 1;

    if (warehouse && city) {
      const pricing = await new Parse.Query('DeliveryPricing')
        .equalTo('warehouse', warehouse)
        .equalTo('destinationCity', city)
        .first(useMasterKey);

      if (pricing) {
        basePrice = pricing.get('basePrice') || 0;
        pricePerKg = pricing.get('pricePerKg') || 0;
        urgencyMultiplier = pricing.get('urgencyMultiplier') || 1;
      }
    }

    const weightCost = totalWeight * pricePerKg;
    const calculatedCost = (basePrice + weightCost) * urgencyMultiplier;

    results.push({
      orderNumber: order.get('orderNumber'),
      deliveryCity: order.get('deliveryCity'),
      totalItems: totalItems,
      totalWeightKg: Math.round(totalWeight * 100) / 100,
      calculatedCost: Math.round(calculatedCost * 100) / 100,
      actualCost: order.get('deliveryCost') || 0
    });
  }

  return results.sort((a, b) => String(a.orderNumber || '').localeCompare(String(b.orderNumber || '')));
});
