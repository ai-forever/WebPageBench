import { computed, ref } from 'vue';

export type GuestRoom = {
  id: string;
  adults: number;
  kids: number[];
};

function newRoomId() {
  return typeof crypto !== 'undefined' && crypto.randomUUID
    ? crypto.randomUUID()
    : `room-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

export function createGuestRoom(adults = 1): GuestRoom {
  return { id: newRoomId(), adults, kids: [] };
}

const rooms = ref<GuestRoom[]>([createGuestRoom(1)]);

export function useHotelGuests() {
  const roomsCount = computed(() => rooms.value.length);
  const guestsCount = computed(() =>
    rooms.value.reduce((sum, room) => sum + room.adults + room.kids.length, 0),
  );
  const childrenCount = computed(() =>
    rooms.value.reduce((sum, room) => sum + room.kids.length, 0),
  );

  function setSingleRoomAdults(adults: number) {
    const n = Math.max(1, Math.min(9, adults));
    rooms.value = [createGuestRoom(n)];
  }

  function setRoomAdults(roomIndex: number, adults: number) {
    const room = rooms.value[roomIndex];
    if (!room) return;
    room.adults = Math.max(1, Math.min(9, Math.round(adults)));
  }

  function addKid(roomIndex: number, age: number) {
    const room = rooms.value[roomIndex];
    if (!room || room.kids.length >= 6) return;
    if (!Number.isInteger(age) || age < 0 || age > 17) return;
    room.kids.push(age);
  }

  function removeKid(roomIndex: number, kidIndex: number) {
    const room = rooms.value[roomIndex];
    if (!room) return;
    room.kids.splice(kidIndex, 1);
  }

  function addRoom(adults = 2) {
    rooms.value.push(createGuestRoom(adults));
  }

  function removeRoom(roomIndex: number) {
    if (roomIndex <= 0 || rooms.value.length <= 1) return;
    rooms.value.splice(roomIndex, 1);
  }

  function guestPayload() {
    const snapshot = rooms.value.map((room) => ({
      adults: room.adults,
      kids: [...room.kids],
    }));
    const guestsCount = snapshot.reduce((sum, room) => sum + room.adults + room.kids.length, 0);
    return {
      rooms: snapshot,
      roomsCount: snapshot.length,
      guestsCount,
    };
  }

  return {
    rooms,
    roomsCount,
    guestsCount,
    childrenCount,
    setSingleRoomAdults,
    setRoomAdults,
    addKid,
    removeKid,
    addRoom,
    removeRoom,
    guestPayload,
  };
}

export function ageWord(age: number) {
  const n10 = age % 10;
  const n100 = age % 100;
  if (n10 === 1 && n100 !== 11) return 'год';
  if (n10 >= 2 && n10 <= 4 && (n100 < 12 || n100 > 14)) return 'года';
  return 'лет';
}
