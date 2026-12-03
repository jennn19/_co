from VMWriter import VMWriter

vm = VMWriter("Main.vm")

vm.write_function("Main.main", 0)

vm.write_push("constant", 1)
vm.write_push("constant", 2)
vm.write_push("constant", 3)

vm.write_call("Math.multiply", 2)

vm.write_arithmetic("add")

vm.write_call("Output.printInt", 1)

vm.write_pop("temp", 0)

vm.write_push("constant", 0)

vm.write_return()

vm.close()

print("Main.vm generated")