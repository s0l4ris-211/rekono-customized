<template>
  <div class="space-y-4 mx-auto mt-3">
    <UAlert
      v-if="!target"
      color="warning"
      variant="subtle"
      icon="i-lucide-triangle-alert"
      description="No target selected. Select a target in the Target section to list its discovered databases"
      class="mb-4"
    />
    <UFormField :required="required" label="Database" name="database">
      <USelectMenu
        :model-value="database"
        class="w-full"
        icon="i-lucide-database"
        placeholder="Select the database to use"
        :items="databaseOptions"
        value-key="id"
        label-key="name"
        description-key="dbms"
        :filter-fields="['name', 'dbms']"
        :disabled="!target"
        size="xl"
        @update:model-value="
          (value) => {
            database = value;
            $emit('update-database', database);
          }
        "
      >
        <template #trailing>
          <UIcon
            v-if="!database"
            class="group-data-[state=open]:rotate-180 transition-transform duration-200"
            name="i-lucide-chevron-down"
          />
          <UButton
            v-else
            icon="i-lucide-x"
            variant="ghost"
            color="neutral"
            size="sm"
            aria-label="Clear database"
            @click="
              database = undefined;
              $emit('update-database', database);
            "
          />
        </template>
      </USelectMenu>
    </UFormField>
  </div>
</template>

<script setup lang="ts">
const props = defineProps<{
  api: typeof useApi;
  required: boolean;
  target: number | undefined;
}>();
const emit = defineEmits<{
  "update-database": [newDatabase: number | undefined];
}>();

const database = ref();
const databaseOptions = ref([]);

function loadDatabases() {
  if (!props.target) {
    databaseOptions.value = [];
    return;
  }
  props.api
    .list("databases/", { target: props.target }, true)
    .then((response) => {
      databaseOptions.value = response.items;
    });
}

watch(
  () => [props.required, props.target],
  () => (props.required && props.target ? loadDatabases() : null),
);
</script>
