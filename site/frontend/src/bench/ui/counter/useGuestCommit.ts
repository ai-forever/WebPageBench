import { HOTEL_EVENTS, useHotelTrackEvent } from '@/hotels/composable/useHotelTrackEvent';
import { useHotelGuests } from '@/hotels/composable/useHotelGuests';

export function useGuestCommit() {
  const guests = useHotelGuests();
  const { send } = useHotelTrackEvent();

  function commit() {
    send(HOTEL_EVENTS.selectGuests, guests.guestPayload());
  }

  return { ...guests, commit };
}
