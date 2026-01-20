// Query 7: List All Couriers
Parse.Cloud.define('query7_listCouriers', async (request) => {
  const useMasterKey = { useMasterKey: true };
  const couriers = await new Parse.Query('Courier')
    .include('vehicle')
    .limit(1000)
    .find(useMasterKey);

  // Re-query to ensure all fields loaded including user
  const courierIds = couriers.map(c => c.id);
  const fullCouriers = await new Parse.Query('Courier')
    .containedIn('objectId', courierIds)
    .include('vehicle')
    .include('user')
    .limit(1000)
    .find(useMasterKey);

  return fullCouriers.map(courier => {
    const vehicle = courier.get('vehicle');
    const user = courier.get('user');
    const username = user?.get('username') || 'N/A';
    return {
      courierId: courier.id,
      username: username,
      rating: courier.get('rating') || 0,
      vehicleType: vehicle?.get('vehicleType') || 'N/A',
      status: courier.get('status')
    };
  }).sort((a, b) => b.rating - a.rating);
});
