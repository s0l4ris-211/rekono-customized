<template>
  <FindingsSingle
    :loading="loading"
    icon="i-lucide-database"
    :api="api"
    :title="database?.name || ''"
    :finding="database"
    entity-name="Database"
    is-asset
    fix-verb="Discard"
    @update="fetch()"
  >
    <template #metadata>
      <div v-if="database?.dbms" class="flex items-center gap-2 flex-wrap">
        <span class="text-muted">DBMS:</span>
        <span class="text-base">{{ database.dbms }}</span>
      </div>
    </template>
    <template #custom>
      <UPageCard
        v-if="database?.table?.length > 0"
        variant="outline"
        :ui="{ header: 'w-full', container: 'min-w-0' }"
      >
        <FindingsTables
          :database="database.id"
          :link-to-original-page="`/projects/${route.params.project_id}/tables?database=${database.id}`"
          disable-url-sync
        />
      </UPageCard>
    </template>
  </FindingsSingle>
</template>

<script setup lang="ts">
const api = useApi("/api/databases/");
const route = useRoute();
const database = ref();
const loading = ref(true);

function fetch(initial: boolean = false) {
  loading.value = true;
  (initial ? api.getOrError : api.get)(`${route.params.database_id}/`)
    .then((response) => {
      database.value = response;
    })
    .finally(() => {
      loading.value = false;
    });
}

onMounted(() => fetch(true));
</script>
