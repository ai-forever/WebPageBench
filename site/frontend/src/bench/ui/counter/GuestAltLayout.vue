<template>
  <FieldShell auto-height>
    <template #label>Гости</template>
    <div class="guest-stack">
    <div v-for="(room, idx) in rooms" :key="room.id" class="guest-room">
      <div v-if="rooms.length > 1" class="room-head">
        <span>{{ idx + 1 }} номер</span>
        <button v-if="idx > 0" type="button" class="room-remove" @click="onRemoveRoom(idx)">
          Удалить
        </button>
      </div>
      <div class="adult-label">Взрослые</div>
      <slot name="adults" :room="room" :index="idx" />
      <div class="kids-row">
        <span v-for="(age, kidIndex) in room.kids" :key="`${room.id}-${kidIndex}`" class="kidChip">
          {{ age }} {{ ageWord(age) }}
          <button type="button" aria-label="Удалить ребёнка" @click="onRemoveKid(idx, kidIndex)">×</button>
        </span>
        <select class="kidSelect" aria-label="Добавить ребёнка" @change="onAddKid(idx, $event)">
          <option value="">Добавить ребёнка</option>
          <option v-for="age in ages" :key="age" :value="String(age)">
            {{ age }} {{ ageWord(age) }}
          </option>
        </select>
      </div>
    </div>
    <button type="button" class="addRoomBtn" @click="onAddRoom">Добавить номер</button>
    </div>
  </FieldShell>
</template>

<script setup lang="ts">
import FieldShell from '@/hotels/components/Home/FieldShell.vue';
import { ageWord } from '@/hotels/composable/useHotelGuests';
import { useGuestCommit } from './useGuestCommit';

const ages = Array.from({ length: 18 }, (_, i) => i);
const { rooms, addKid, removeKid, addRoom, removeRoom, commit } = useGuestCommit();

function onAddKid(roomIndex: number, event: Event) {
  const el = event.target as HTMLSelectElement;
  const raw = el.value;
  el.value = '';
  if (raw === '') return;
  addKid(roomIndex, Number(raw));
  commit();
}

function onRemoveKid(roomIndex: number, kidIndex: number) {
  removeKid(roomIndex, kidIndex);
  commit();
}

function onAddRoom() {
  addRoom();
  commit();
}

function onRemoveRoom(roomIndex: number) {
  removeRoom(roomIndex);
  commit();
}
</script>

<style scoped>
.guest-stack {
  display: flex;
  flex-direction: column;
  inline-size: 100%;
}

.guest-room + .guest-room {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid var(--bench-border, rgba(41, 47, 55, 0.12));
}

.room-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  font-weight: 600;
  color: var(--bench-text, #2d3137);
  margin-bottom: 4px;
}

.room-remove,
.addRoomBtn {
  border: 0;
  background: transparent;
  color: var(--bench-primary, #0e41d2);
  font-weight: 600;
  cursor: pointer;
  padding: 0;
  font-size: 13px;
}

.adult-label {
  font-size: 12px;
  color: var(--bench-text-muted, rgba(45, 49, 55, 0.7));
  margin-bottom: 4px;
}

.kids-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 8px;
}

.kidChip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: var(--bench-primary-light, #f4f4f4);
  color: var(--bench-text, #2d3137);
  border-radius: 999px;
  padding: 2px 8px;
  font-size: 13px;
}

.kidChip button {
  border: 0;
  background: transparent;
  color: inherit;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.kidSelect {
  border: 1px solid var(--bench-border, #c4c4c4);
  border-radius: 8px;
  background: var(--bench-surface-elevated, #fff);
  color: var(--bench-text, #2d3137);
  font-size: 14px;
  padding: 4px 8px;
  max-inline-size: 100%;
}

.addRoomBtn {
  margin-top: 8px;
  font-size: 14px;
}
</style>
