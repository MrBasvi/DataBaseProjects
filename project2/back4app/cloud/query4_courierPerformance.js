// Query 4: Courier Performance
Parse.Cloud.define('query4_courierPerformance', async (request) => {
  const useMasterKey = { useMasterKey: true };

  // Get all couriers with vehicle and user
  const couriers = await new Parse.Query('Courier')
    .include('vehicle')
    .include('user')
    .limit(1000)
    .find(useMasterKey);

  const courierIds = couriers.map(c => c.id);

  // Re-query couriers to ensure all fields are loaded including username
  const fullCouriers = await new Parse.Query('Courier')
    .containedIn('objectId', courierIds)
    .include('vehicle')
    .include('user')
    .limit(1000)
    .find(useMasterKey);

  // Get all orders
  const orders = await new Parse.Query('Order')
    .containedIn('courier', courierIds.map(id => ({ __type: 'Pointer', className: 'Courier', objectId: id })))
    .limit(10000)
    .find(useMasterKey);

  // Build results
  const results = [];
  const sevenDaysAgo = new Date();
  sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
  
  for (const courier of fullCouriers) {
    const courierOrders = orders.filter(o => o.get('courier')?.id === courier.id);
    const completedCount = courierOrders.filter(o => o.get('orderStatus') === 'delivered').length;
    const pendingCount = courierOrders.filter(o => o.get('orderStatus') === 'pending').length;  // Только pending, не in_transit
    
    // totalRevenue = сумма delivered заказов за последние 7 дней
    const totalRevenue = courierOrders
      .filter(o => o.get('orderStatus') === 'delivered' && o.get('createdAt') >= sevenDaysAgo)
      .reduce((sum, o) => sum + (o.get('deliveryCost') || 0), 0);

    const user = courier.get('user');
    const username = user?.get('username') || 'N/A';
    const vehicle = courier.get('vehicle');

    results.push({
      courierId: courier.id,
      username: username,
      status: courier.get('status'),
      rating: courier.get('rating') || 0,
      completedOrders: completedCount,
      pendingOrders: pendingCount,
      totalRevenue: Math.round(totalRevenue * 100) / 100,
      vehicleType: vehicle?.get('vehicleType') || 'N/A',
      licensePlate: vehicle?.get('licensePlate') || 'N/A'
    });
  }

  return results.sort((a, b) => {
    // Рейтинг ↓, выполнено ↓, выручка ↓, имя ↑ — как в SQL
    if (b.rating !== a.rating) return b.rating - a.rating;
    if (b.completedOrders !== a.completedOrders) return b.completedOrders - a.completedOrders;
    if (b.totalRevenue !== a.totalRevenue) return b.totalRevenue - a.totalRevenue;
    return String(a.username || '').localeCompare(String(b.username || ''));
  });
});
