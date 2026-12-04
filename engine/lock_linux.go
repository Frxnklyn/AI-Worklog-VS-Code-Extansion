package main

import (
	"os"
	"syscall"
)

func lockFile(f *os.File) (func(), error) {
	e := syscall.Flock(int(f.Fd()), syscall.LOCK_EX)
	return func() { syscall.Flock(int(f.Fd()), syscall.LOCK_UN) }, e
}
