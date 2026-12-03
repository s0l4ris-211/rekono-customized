<template>
  <FindingsMultiple
    endpoint="/api/tables/"
    entity-name="Table"
    entity-name-plural="Tables"
    icon="i-lucide-table"
    :columns="columns"
    :ordering="['id', 'name']"
    :custom-default-filters="database ? { database: database } : undefined"
    is-asset
    disable-item-link
    :disable-url-sync="disableUrlSync"
    :link-to-original-page="linkToOriginalPage"
  />
</template>

<script setup lang="ts">
const props = defineProps<{
  database?: number;
  disableUrlSync?: boolean;
  linkToOriginalPage?: string;
}>();
const { database } = toRefs(props);
const route = useRoute();
const table = useTable();

const columns = computed(() => [
  {
    accessorKey: "name",
    header: "Name",
    icon: "i-lucide-table",
    cell: ({ row }) => table.valueCell(row.getValue("name")),
  },
  {
    accessorKey: "columns",
    header: "Columns",
    icon: "i-lucide-columns-3",
    cell: ({ row }) => {
      const basePath = `/columns?table=${row.original.id}`;
      return table.counterCell(
        row.original?.column?.length,
        route.params.project_id
          ? `/projects/${route.params.project_id}${basePath}`
          : basePath,
      );
    },
  },
]);
</script>
