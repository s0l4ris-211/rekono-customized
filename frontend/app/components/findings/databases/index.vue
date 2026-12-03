<template>
  <FindingsMultiple
    endpoint="/api/databases/"
    entity-name="Database"
    entity-name-plural="Databases"
    icon="i-lucide-database"
    :columns="columns"
    :ordering="['id', 'name', 'dbms']"
    is-asset
    disable-item-link
    :disable-url-sync="disableUrlSync"
    :link-to-original-page="linkToOriginalPage"
  />
</template>

<script setup lang="ts">
defineProps<{ disableUrlSync?: boolean; linkToOriginalPage?: string }>();
const route = useRoute();
const table = useTable();

const columns = computed(() => [
  {
    accessorKey: "name",
    header: "Name",
    icon: "i-lucide-database",
    cell: ({ row }) => table.valueCell(row.getValue("name")),
  },
  {
    accessorKey: "dbms",
    header: "DBMS",
    icon: "i-lucide-server-cog",
    cell: ({ row }) => table.valueCell(row.getValue("dbms")),
  },
  {
    accessorKey: "tables",
    header: "Tables",
    icon: "i-lucide-table",
    cell: ({ row }) => {
      const basePath = `/tables?database=${row.original.id}`;
      return table.counterCell(
        row.original?.table?.length,
        route.params.project_id
          ? `/projects/${route.params.project_id}${basePath}`
          : basePath,
      );
    },
  },
]);
</script>
