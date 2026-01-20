// Query 1: Courier Orders (with weight and tracking)
Parse.Cloud.define('query1_courierOrders', async (request) => {
  const { courierId } = request.params || {};
  if (!courierId) return [];
  const useMasterKey = { useMasterKey: true };

  // Get orders for courier
  const orders = await new Parse.Query('Order')
    .equalTo('courier', { __type: 'Pointer', className: 'Courier', objectId: courierId })
    .descending('createdAt')
    .limit(1000)
    .find(useMasterKey);

  const orderIds = orders.map(o => o.id);
  
  // Get order items with products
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

  // Get tracking events
  let eventsMap = new Map();
  if (orderIds.length) {
    const events = await new Parse.Query('TrackingEvent')
      .containedIn('order', orderIds.map(id => ({ __type: 'Pointer', className: 'Order', objectId: id })))
      .limit(10000)
      .find(useMasterKey);

    for (const ev of events) {
      const orderId = ev.get('order').id;
      if (!eventsMap.has(orderId)) eventsMap.set(orderId, []);
      eventsMap.get(orderId).push(ev);
    }
  }

  // Format results
  const results = orders.map(order => {
    const items = itemsMap.get(order.id) || [];
    const events = eventsMap.get(order.id) || [];
    
    let totalWeight = 0;
    for (const item of items) {
      const product = item.get('product');
      if (product) {
        totalWeight += (product.get('weightKg') || 0) * (item.get('quantity') || 0);
      }
    }

    return {
      orderNumber: order.get('orderNumber'),
      recipientName: order.get('recipientName'),
      orderStatus: order.get('orderStatus'),
      totalWeightKg: Math.round(totalWeight * 100) / 100,
      deliveryCost: order.get('deliveryCost') || 0,
      urgencyLevel: order.get('urgencyLevel'),
      trackingEventsCount: events.length
    };
  });
  
  return results.sort((a, b) => String(a.orderNumber || '').localeCompare(String(b.orderNumber || '')));
});
