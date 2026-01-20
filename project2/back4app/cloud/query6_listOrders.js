// Query 6: List All Orders
Parse.Cloud.define('query6_listOrders', async (request) => {
  const useMasterKey = { useMasterKey: true };
  const orders = await new Parse.Query('Order')
    .include('courier')
    .limit(1000)
    .find(useMasterKey);

  // Get all courier IDs
  const courierIds = orders
    .map(o => o.get('courier')?.id)
    .filter(id => id)
    .filter((v, i, a) => a.indexOf(v) === i);

  // Re-query couriers to ensure all fields are loaded including user
  let courierUsernamesMap = new Map();
  if (courierIds.length) {
    const couriers = await new Parse.Query('Courier')
      .containedIn('objectId', courierIds)
      .include('user')
      .limit(1000)
      .find(useMasterKey);
    
    for (const c of couriers) {
      const user = c.get('user');
      courierUsernamesMap.set(c.id, user?.get('username') || 'N/A');
    }
  }

  return orders.map(order => {
    const courier = order.get('courier');
    const courierId = courier ? (typeof courier === 'object' ? courier.id : courier) : null;
    const username = courierIds.length > 0 && courierId ? (courierUsernamesMap.get(courierId) || 'N/A') : 'N/A';
    
    return {
      orderNumber: order.get('orderNumber'),
      orderStatus: order.get('orderStatus'),
      deliveryCost: order.get('deliveryCost') || 0,
      urgencyLevel: order.get('urgencyLevel'),
      courierUsername: username
    };
  }).sort((a, b) => String(a.orderNumber).localeCompare(String(b.orderNumber)));
});
