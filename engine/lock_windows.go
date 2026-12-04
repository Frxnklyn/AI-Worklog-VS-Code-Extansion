package main

import (
	"os"
	"syscall"
	"unsafe"
)

var kernel = syscall.NewLazyDLL("kernel32.dll")
var lockProc = kernel.NewProc("LockFileEx")
var unlockProc = kernel.NewProc("UnlockFileEx")

func lockFile(f *os.File) (func(), error) {
	var ov syscall.Overlapped
	r, _, e := lockProc.Call(f.Fd(), 2, 0, 1, 0, uintptr(unsafe.Pointer(&ov)))
	if r == 0 {
		return nil, e
	}
	return func() { unlockProc.Call(f.Fd(), 0, 1, 0, uintptr(unsafe.Pointer(&ov))) }, nil
}
