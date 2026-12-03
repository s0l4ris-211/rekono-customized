<template>
  <div class="space-y-4 mx-auto mt-3">
    <UAlert
      v-if="!database"
      color="warning"
      variant="subtle"
      icon="i-lucide-triangle-alert"
      description="No database selected. Select a database in the Databases section to list its discovered tables"
      class="mb-4"
    />
    <UFormField :required="required" label="Table" name="table">
      <USelectMenu
        :model-value="table"
        class="w-full"
        icon="i-lucide-table"
        placeholder="Select the table to use"
        :items="tableOptions"
        value-key="id"
        label-key="name"
        :filter-fields="['name']"
        :disabled="!database"
        size="xl"
        @update:model-value="
          (value) => {
            table = value;
            $emit('update-table', table);
          }
        "
      >
        <template #trailing>
          <UIcon
            v-if="!table"
            class="group-data-[state=open]:rotate-180 transition-transform duration-200"
            name="i-lucide-chevron-down"
          />
          <UButton
            v-else
            icon="i-lucide-x"
            variant="ghost"
            color="neutral"
            size="sm"
            aria-label="Clear table"
            @click="
              table = undefined;
              $emit('update-table', table);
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
  database: number | undefined;
}>();
const emit = defineEmits<{
  "update-table": [newTable: number | undefined];
}>();

const table = ref();
const tableOptions = ref([]);

function loadTables() {
  if (!props.database) {
    tableOptions.value = [];
    return;
  }
  props.api
    .list("tables/", { database: props.database }, true)
    .then((response) => {
      tableOptions.value = response.items;
    });
}

watch(
  () => [props.required, props.database],
  () => (props.required && props.database ? loadTables() : null),
);
</script>
