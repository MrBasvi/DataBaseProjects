// Query 5: Delivery History
Parse.Cloud.define('query5_deliveryHistory', async (request) => {
  const useMasterKey = { useMasterKey: true };
  const thirtyDaysAgo = new Date();
  thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);

  // Get tracking events from last 30 days
  const events = await new Parse.Query('TrackingEvent')
    .greaterThanOrEqualTo('eventTimestamp', thirtyDaysAgo)
    .include('order')
    .include('order.courier')
    .limit(10000)
    .find(useMasterKey);

  // Get all courier IDs from events
  const courierIds = events
    .map(e => e.get('order')?.get('courier')?.id)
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

  const results = [];
  for (const event of events) {
    const order = event.get('order');
    if (order) {
      const courier = order.get('courier');
      const courierId = courier ? (typeof courier === 'object' ? courier.id : courier) : null;
      let courierName = 'N/A';
      
      if (courierId) {
        courierName = courierUsernamesMap.get(courierId) || 'N/A';
      }

      const ts = event.get('eventTimestamp');
      const eventTs = ts ? new Date(ts).toISOString() : null;

      results.push({
        orderNumber: order.get('orderNumber'),
        recipientName: order.get('recipientName'),
        eventType: event.get('eventType'),
        eventTimestamp: eventTs,
        orderStatus: order.get('orderStatus'),
        courierUsername: courierName
      });
    }
  }

  // Sort by order number, then event timestamp (ascending)
  return results.sort((a, b) => {
    const orderCompare = String(a.orderNumber || '').localeCompare(String(b.orderNumber || ''));
    if (orderCompare !== 0) return orderCompare;
    return new Date(a.eventTimestamp || 0) - new Date(b.eventTimestamp || 0);
  });
});
