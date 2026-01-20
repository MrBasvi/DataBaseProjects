// Query 2: Routes with Load Percentage
Parse.Cloud.define('query2_routesLoad', async (request) => {
  const useMasterKey = { useMasterKey: true };

  // Get all routes with full tree: courier + vehicle
  const routes = await new Parse.Query('Route')
    .include('courier')
    .include('courier.vehicle')
    .limit(1000)
    .find(useMasterKey);

  const routeIds = routes.map(r => r.id);

  // Get route stops
  let stopsMap = new Map();
  if (routeIds.length) {
    const stops = await new Parse.Query('RouteStop')
      .containedIn('route', routeIds.map(id => ({ __type: 'Pointer', className: 'Route', objectId: id })))
      .include('order')
      .limit(10000)
      .find(useMasterKey);

    for (const stop of stops) {
      const routeId = stop.get('route').id;
      if (!stopsMap.has(routeId)) stopsMap.set(routeId, []);
      stopsMap.get(routeId).push(stop);
    }
  }

  // Get order items for weight calculation
  let orderWeights = new Map();
  const allOrderIds = Array.from(stopsMap.values())
    .flat()
    .map(s => s.get('order').id)
    .filter((v, i, a) => a.indexOf(v) === i);

  if (allOrderIds.length) {
    const items = await new Parse.Query('OrderItem')
      .containedIn('order', allOrderIds.map(id => ({ __type: 'Pointer', className: 'Order', objectId: id })))
      .include('product')
      .limit(10000)
      .find(useMasterKey);

    for (const item of items) {
      const orderId = item.get('order').id;
      const product = item.get('product');
      const weight = (product?.get('weightKg') || 0) * (item.get('quantity') || 0);
      
      if (!orderWeights.has(orderId)) orderWeights.set(orderId, 0);
      orderWeights.set(orderId, orderWeights.get(orderId) + weight);
    }
  }

  // Calculate route totals
  return routes.map(route => {
    const stops = stopsMap.get(route.id) || [];
    let totalWeight = 0;
    
    for (const stop of stops) {
      const orderId = stop.get('order').id;
      totalWeight += orderWeights.get(orderId) || 0;
    }

    const courier = route.get('courier');
    const vehicle = courier?.get('vehicle');
    const capacity = vehicle?.get('capacityKg') || 30;
    const loadPercent = capacity > 0 ? Math.round((totalWeight / capacity * 100) * 100) / 100 : 0;

    // Extract date string from Parse Date object
    const routeDateObj = route.get('routeDate');
    let routeDateStr = 'N/A';
    if (routeDateObj) {
      try {
        if (typeof routeDateObj === 'string') {
          routeDateStr = routeDateObj.split('T')[0];
        } else if (routeDateObj.__type === 'Date' && routeDateObj.iso) {
          routeDateStr = routeDateObj.iso.split('T')[0];
        } else if (routeDateObj instanceof Date) {
          routeDateStr = routeDateObj.toISOString().split('T')[0];
        }
      } catch (e) {
        routeDateStr = 'N/A';
      }
    }

    return {
      routeId: route.id,
      courierId: courier?.id || 'N/A',
      routeDate: routeDateStr,
      totalStops: stops.length,
      totalWeightKg: Math.round(totalWeight * 100) / 100,
      capacityKg: capacity,
      loadPercent: loadPercent
    };
  }).sort((a, b) => b.loadPercent - a.loadPercent);
});
