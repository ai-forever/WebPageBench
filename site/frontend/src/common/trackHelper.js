export function _logActivity(vm, activity) {
  try {
    const trackerHost = vm && (vm.$root || vm);
    if (trackerHost && typeof trackerHost.logActivity === 'function') {
      return Promise.resolve(trackerHost.logActivity(activity));
    }
  } catch (e) {
    console.log('Error sending activity', e);
  }
  return Promise.resolve();
}

export default { _logActivity };


